from __future__ import annotations

import json
import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Dict, Iterator, List, Mapping, Optional, Sequence

from . import paths
from .db import Database, marks
from .domain import Event, Move

MAX_CONTENT_CHARS = 20000

OWNERS: Mapping[str, frozenset] = {
    "trace.boundary": frozenset({"tracer", "orchestrator"}),
    "trace.kind": frozenset({"tracer"}),
    "trace.gate": frozenset({"tracer"}),
    "attribution": frozenset({"tracer"}),
    "operations": frozenset({"evaluator"}),
    "cognition_reading": frozenset({"evaluator"}),
    "outcome_reading": frozenset({"evaluator"}),
    "floor_check": frozenset({"evaluator"}),
    "case_2x2": frozenset({"evaluator"}),
    "situation": frozenset({"evaluator"}),
    "markers": frozenset({"evaluator"}),
    "uptake": frozenset({"evaluator"}),
    "move_effect": frozenset({"evaluator"}),
    "decision": frozenset({"recommender"}),
    "guard": frozenset({"guard"}),
    "delivery": frozenset({"steering_queue"}),
    "dispute": frozenset({"person"}),
    "proposal": frozenset({"steward"}),
    "error": frozenset({"runner", "orchestrator"}),
}

_SCHEMA = """
CREATE SEQUENCE IF NOT EXISTS event_seq;
CREATE SEQUENCE IF NOT EXISTS annotation_seq;
CREATE SEQUENCE IF NOT EXISTS move_seq;
CREATE TABLE IF NOT EXISTS events (
  seq BIGINT NOT NULL DEFAULT nextval('event_seq'),
  id VARCHAR PRIMARY KEY,
  ts VARCHAR NOT NULL,
  actor VARCHAR NOT NULL,
  kind VARCHAR NOT NULL,
  content VARCHAR NOT NULL,
  meta JSON NOT NULL
);
CREATE TABLE IF NOT EXISTS traces (
  id VARCHAR PRIMARY KEY,
  state VARCHAR NOT NULL,
  kind_of_work VARCHAR,
  phase VARCHAR,
  opened_ts DOUBLE NOT NULL,
  updated_ts DOUBLE NOT NULL,
  evaluated_seq BIGINT NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS trace_events (
  event_id VARCHAR,
  trace_id VARCHAR NOT NULL,
  PRIMARY KEY (event_id, trace_id)
);
CREATE TABLE IF NOT EXISTS annotations (
  n BIGINT NOT NULL DEFAULT nextval('annotation_seq'),
  id VARCHAR PRIMARY KEY,
  trace_id VARCHAR,
  type VARCHAR NOT NULL,
  author VARCHAR NOT NULL,
  provenance JSON NOT NULL,
  body JSON NOT NULL,
  supersedes VARCHAR,
  ts DOUBLE NOT NULL
);
CREATE TABLE IF NOT EXISTS moves (
  n BIGINT NOT NULL DEFAULT nextval('move_seq'),
  id VARCHAR PRIMARY KEY,
  trace_id VARCHAR,
  kind VARCHAR NOT NULL,
  practice VARCHAR NOT NULL,
  text VARCHAR NOT NULL,
  deliver_at VARCHAR NOT NULL,
  expires VARCHAR NOT NULL,
  status VARCHAR NOT NULL,
  decision_id VARCHAR,
  created_ts DOUBLE NOT NULL,
  delivered_ts DOUBLE
);
CREATE TABLE IF NOT EXISTS checkpoints (
  stage VARCHAR PRIMARY KEY,
  seq BIGINT NOT NULL
)
"""


class OwnershipError(Exception):
    pass


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:10]}"


@dataclass(frozen=True)
class Trace:
    id: str
    state: str
    kind_of_work: Optional[str]
    phase: Optional[str]
    evaluated_seq: int


@dataclass(frozen=True)
class Annotation:
    id: str
    trace_id: Optional[str]
    type: str
    by: str
    provenance: Mapping[str, Any]
    body: Mapping[str, Any]
    supersedes: Optional[str]
    ts: float


def _loads(value: Any) -> Any:
    return json.loads(value) if isinstance(value, str) else value


class SessionStore:
    """One session's raw events, traces, annotations and steering queue.

    Raw events and annotations are append-only: this class exposes no way to change or delete them.
    Forgetting a session removes its whole database file.
    """

    def __init__(self, key: str, db_path: Optional[Path] = None):
        self.key = key
        self._db = Database(db_path or paths.session_dir(key) / "events.duckdb", _SCHEMA)
        self._migrate_trace_events()

    def _migrate_trace_events(self) -> None:
        """One event may belong to several traces, one per topic (#39 item 1). Migrate the single-key layout, copying its rows."""
        rows = self._db.rows("DESCRIBE trace_events")
        if not rows:
            return
        pk = [row["column_name"] for row in rows if row.get("key") == "PRI"]
        if pk == ["event_id"]:
            with self._db.transaction():
                self._db.execute(
                    "CREATE TABLE trace_events_multi (event_id VARCHAR, trace_id VARCHAR NOT NULL, "
                    "PRIMARY KEY (event_id, trace_id))"
                )
                self._db.execute("INSERT INTO trace_events_multi SELECT event_id, trace_id FROM trace_events")
                self._db.execute("DROP TABLE trace_events")
                self._db.execute("ALTER TABLE trace_events_multi RENAME TO trace_events")

    def close(self) -> None:
        self._db.close()

    @contextmanager
    def transaction(self) -> Iterator[SessionStore]:
        with self._db.transaction():
            yield self

    # events
    def append_events(self, events: Sequence[Event]) -> List[Event]:
        stored: List[Event] = []
        with self._db.transaction():
            for event in events:
                content, meta = event.content, dict(event.meta)
                if len(content) > MAX_CONTENT_CHARS:
                    meta["truncated_from"] = len(content)
                    content = content[:MAX_CONTENT_CHARS]
                inserted = self._db.rows(
                    "INSERT INTO events (id, ts, actor, kind, content, meta) VALUES (?,?,?,?,?,?) "
                    "ON CONFLICT DO NOTHING RETURNING seq",
                    (event.id, event.ts, event.actor, event.kind, content, json.dumps(meta)),
                )
                if inserted:
                    stored.append(replace(event, content=content, meta=meta, seq=int(inserted[0]["seq"])))
        return stored

    def events(self, after_seq: int = 0, ids: Optional[Sequence[str]] = None) -> List[Event]:
        if ids is not None:
            if not ids:
                return []
            rows = self._db.rows(f"SELECT * FROM events WHERE id IN ({marks(ids)}) ORDER BY seq", tuple(ids))
        else:
            rows = self._db.rows("SELECT * FROM events WHERE seq > ? ORDER BY seq", (after_seq,))
        return [self._event(row) for row in rows]

    def last_seq(self) -> int:
        return int(self._db.value("SELECT COALESCE(MAX(seq), 0) FROM events"))

    def cursor(self) -> Dict[str, int]:
        """Where the append-only logs end now: pass its parts to events(after_seq=), annotations(skip=) and moves(skip=)."""
        return {
            "events": self.last_seq(),
            "annotations": int(self._db.value("SELECT COUNT(*) FROM annotations")),
            "moves": int(self._db.value("SELECT COUNT(*) FROM moves")),
        }

    def _event(self, row: Mapping[str, Any]) -> Event:
        return Event(
            id=row["id"], session=self.key, ts=row["ts"], actor=row["actor"], kind=row["kind"],
            content=row["content"], meta=_loads(row["meta"]), seq=int(row["seq"]),
        )

    # checkpoints
    def checkpoint(self, stage: str) -> int:
        value = self._db.value("SELECT seq FROM checkpoints WHERE stage = ?", (stage,))
        return int(value) if value is not None else 0

    def set_checkpoint(self, stage: str, seq: int) -> None:
        self._db.execute(
            "INSERT INTO checkpoints (stage, seq) VALUES (?, ?) ON CONFLICT (stage) DO UPDATE SET seq = excluded.seq",
            (stage, seq),
        )

    # traces
    def open_trace(self, kind_of_work: Optional[str], state: str, phase: Optional[str] = None) -> Trace:
        trace_id = new_id("tr")
        now = time.time()
        self._db.execute(
            "INSERT INTO traces (id, state, kind_of_work, phase, opened_ts, updated_ts) VALUES (?,?,?,?,?,?)",
            (trace_id, state, kind_of_work, phase, now, now),
        )
        return Trace(trace_id, state, kind_of_work, phase, 0)

    def set_trace(self, trace_id: str, **fields: Any) -> None:
        unknown = set(fields) - {"state", "kind_of_work", "phase", "evaluated_seq"}
        if unknown:
            raise ValueError(f"unknown trace fields {sorted(unknown)}")
        assignments = ", ".join(f"{name} = ?" for name in fields)
        self._db.execute(
            f"UPDATE traces SET {assignments}, updated_ts = ? WHERE id = ?", (*fields.values(), time.time(), trace_id)
        )

    def trace(self, trace_id: str) -> Optional[Trace]:
        row = self._db.one("SELECT * FROM traces WHERE id = ?", (trace_id,))
        return self._trace(row) if row else None

    def traces(self, states: Optional[Sequence[str]] = None) -> List[Trace]:
        if states:
            rows = self._db.rows(f"SELECT * FROM traces WHERE state IN ({marks(states)}) ORDER BY opened_ts", tuple(states))
        else:
            rows = self._db.rows("SELECT * FROM traces ORDER BY opened_ts")
        return [self._trace(row) for row in rows]

    @staticmethod
    def _trace(row: Mapping[str, Any]) -> Trace:
        return Trace(row["id"], row["state"], row["kind_of_work"], row["phase"], int(row["evaluated_seq"]))

    def assign_events(self, trace_id: str, event_ids: Sequence[str]) -> List[str]:
        assigned: List[str] = []
        for event_id in event_ids:
            inserted = self._db.rows(
                "INSERT INTO trace_events (event_id, trace_id) VALUES (?, ?) ON CONFLICT DO NOTHING RETURNING event_id",
                (event_id, trace_id),
            )
            assigned.extend(row["event_id"] for row in inserted)
        return assigned

    def trace_event_ids(self, trace_id: str) -> List[str]:
        rows = self._db.rows(
            "SELECT te.event_id FROM trace_events te JOIN events e ON e.id = te.event_id WHERE te.trace_id = ? ORDER BY e.seq",
            (trace_id,),
        )
        return [row["event_id"] for row in rows]

    def unassigned_events(self, before_seq: int, limit: int) -> List[Event]:
        rows = self._db.rows(
            "SELECT * FROM events WHERE seq <= ? AND id NOT IN (SELECT event_id FROM trace_events) ORDER BY seq DESC LIMIT ?",
            (before_seq, limit),
        )
        return [self._event(row) for row in reversed(rows)]

    # annotations
    def annotate(
        self,
        trace_id: Optional[str],
        type_: str,
        by: str,
        body: Mapping[str, Any],
        provenance: Optional[Mapping[str, Any]] = None,
        supersedes: Optional[str] = None,
    ) -> Annotation:
        owner = by.split("@", 1)[0]
        if owner not in OWNERS.get(type_, frozenset()):
            raise OwnershipError(f"'{owner}' may not write '{type_}' annotations")
        annotation = Annotation(
            id=new_id("an"), trace_id=trace_id, type=type_, by=by,
            provenance=dict(provenance or {}), body=dict(body), supersedes=supersedes, ts=time.time(),
        )
        self._db.execute(
            "INSERT INTO annotations (id, trace_id, type, author, provenance, body, supersedes, ts) VALUES (?,?,?,?,?,?,?,?)",
            (annotation.id, trace_id, type_, by, json.dumps(annotation.provenance), json.dumps(annotation.body),
             supersedes, annotation.ts),
        )
        return annotation

    def annotations(self, trace_id: Optional[str] = None, types: Optional[Sequence[str]] = None,
                    skip: int = 0) -> List[Annotation]:
        clauses: List[str] = []
        params: List[Any] = []
        if trace_id is not None:
            clauses.append("trace_id = ?")
            params.append(trace_id)
        if types:
            clauses.append(f"type IN ({marks(types)})")
            params.extend(types)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        return [
            Annotation(
                id=row["id"], trace_id=row["trace_id"], type=row["type"], by=row["author"],
                provenance=_loads(row["provenance"]), body=_loads(row["body"]),
                supersedes=row["supersedes"], ts=row["ts"],
            )
            for row in self._db.rows(f"SELECT * FROM annotations {where} ORDER BY n OFFSET ?", (*params, skip))
        ]

    def annotation(self, annotation_id: str) -> Optional[Annotation]:
        return next((a for a in self.annotations() if a.id == annotation_id), None)

    def latest(self, trace_id: str, type_: str) -> Optional[Annotation]:
        found = self.annotations(trace_id, [type_])
        return found[-1] if found else None

    # steering queue
    def enqueue(self, move: Move) -> Move:
        self._db.execute(
            "INSERT INTO moves (id, trace_id, kind, practice, text, deliver_at, expires, status, decision_id, created_ts) "
            "VALUES (?,?,?,?,?,?,?,?,?,?)",
            (move.id, move.trace_id, move.kind, move.practice, move.text, move.deliver_at, move.expires,
             move.status, move.decision_id, time.time()),
        )
        return move

    def moves(self, statuses: Optional[Sequence[str]] = None, trace_id: Optional[str] = None, skip: int = 0) -> List[Move]:
        clauses: List[str] = []
        params: List[Any] = []
        if statuses:
            clauses.append(f"status IN ({marks(statuses)})")
            params.extend(statuses)
        if trace_id is not None:
            clauses.append("trace_id = ?")
            params.append(trace_id)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        return [
            Move(
                id=row["id"], session=self.key, trace_id=row["trace_id"], kind=row["kind"], practice=row["practice"],
                text=row["text"], deliver_at=row["deliver_at"], expires=row["expires"], status=row["status"],
                decision_id=row["decision_id"],
            )
            for row in self._db.rows(f"SELECT * FROM moves {where} ORDER BY n OFFSET ?", (*params, skip))
        ]

    def set_move_status(self, move_id: str, status: str) -> None:
        delivered = time.time() if status == "delivered" else None
        self._db.execute(
            "UPDATE moves SET status = ?, delivered_ts = COALESCE(?, delivered_ts) WHERE id = ?",
            (status, delivered, move_id),
        )

    def development_moves_count(self, trace_id: str) -> int:
        return int(self._db.value(
            "SELECT COUNT(*) FROM moves WHERE trace_id = ? AND kind = 'development' "
            "AND status IN ('pending','delivered','shadow')",
            (trace_id,),
        ))

    def summary(self) -> Dict[str, Any]:
        return {
            "events": self.last_seq(),
            "traces": [{"id": t.id, "state": t.state, "kind": t.kind_of_work, "phase": t.phase} for t in self.traces()],
            "pending_moves": [m.id for m in self.moves(["pending"])],
            "standing_moves": [m.id for m in self.moves(["delivered"]) if m.kind in ("standing", "delegated")],
        }
