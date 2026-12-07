from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence

from . import paths
from .db import Database, marks
from .domain import SCALE, scale_rank

_SCHEMA = """
CREATE SEQUENCE IF NOT EXISTS reading_seq;
CREATE SEQUENCE IF NOT EXISTS kind_seq;
CREATE TABLE IF NOT EXISTS readings (
  n BIGINT NOT NULL DEFAULT nextval('reading_seq'),
  template VARCHAR NOT NULL,
  kind VARCHAR,
  cell VARCHAR NOT NULL,
  level VARCHAR NOT NULL,
  evidence INTEGER NOT NULL,
  session VARCHAR NOT NULL,
  trace_id VARCHAR NOT NULL,
  ts DOUBLE NOT NULL
);
CREATE TABLE IF NOT EXISTS uptake (
  term VARCHAR PRIMARY KEY,
  introduced_trace VARCHAR NOT NULL,
  introduced_ts DOUBLE NOT NULL,
  status VARCHAR NOT NULL,
  checks INTEGER NOT NULL DEFAULT 0,
  updated_ts DOUBLE NOT NULL
);
CREATE TABLE IF NOT EXISTS kind_history (
  n BIGINT NOT NULL DEFAULT nextval('kind_seq'),
  trace_id VARCHAR PRIMARY KEY,
  template VARCHAR NOT NULL,
  kind VARCHAR NOT NULL,
  session VARCHAR NOT NULL,
  human_role VARCHAR NOT NULL,
  zombie BOOLEAN NOT NULL,
  outcome_ok BOOLEAN NOT NULL,
  floors_ok BOOLEAN NOT NULL,
  ts DOUBLE NOT NULL
);
CREATE TABLE IF NOT EXISTS proposals (
  id VARCHAR PRIMARY KEY,
  template VARCHAR NOT NULL,
  kind VARCHAR NOT NULL,
  type VARCHAR NOT NULL,
  status VARCHAR NOT NULL,
  rationale VARCHAR NOT NULL,
  evidence JSON NOT NULL,
  notified BOOLEAN NOT NULL DEFAULT false,
  created_ts DOUBLE NOT NULL,
  updated_ts DOUBLE NOT NULL
)
"""

TABLES = ("readings", "uptake", "kind_history", "proposals")


@dataclass(frozen=True)
class ProfileCell:
    cell: str
    level: str
    weight: float
    readings: int
    settled: bool


@dataclass(frozen=True)
class KindTrace:
    trace_id: str
    human_role: str
    zombie: bool
    outcome_ok: bool
    floors_ok: bool
    ts: float = 0.0


@dataclass(frozen=True)
class Proposal:
    id: str
    template: str
    kind: str
    type: str
    status: str
    rationale: str
    evidence: Mapping[str, Any]
    notified: bool = False
    created_ts: float = 0.0


class Record:
    """The person's private, persistent record across sessions. Never reaches the working agent."""

    def __init__(self, db_path: Optional[Path] = None):
        self._db = Database(db_path or paths.record_db(), _SCHEMA)

    def close(self) -> None:
        self._db.close()

    def add_readings(self, template: str, kind: Optional[str], session: str, trace_id: str,
                     cells: Sequence[Mapping[str, Any]]) -> None:
        now = time.time()
        with self._db.transaction():
            for cell in cells:
                if cell.get("level") in SCALE and cell.get("level") != "no_evidence":
                    self._db.execute(
                        "INSERT INTO readings (template, kind, cell, level, evidence, session, trace_id, ts) "
                        "VALUES (?,?,?,?,?,?,?,?)",
                        (template, kind, cell["cell"], cell["level"], int(cell.get("evidence", 0)), session, trace_id, now),
                    )

    def profile(self, template: str, cells: Optional[Sequence[str]] = None, *, decay: float = 0.8,
                threshold: float = 2.0, window: int = 10) -> Dict[str, ProfileCell]:
        """Recency-weighted level per cell; a cell is settled once its evidence weight passes the threshold."""
        rows = self._db.rows("SELECT cell, level, evidence FROM readings WHERE template = ? ORDER BY n DESC", (template,))
        by_cell: Dict[str, List[Dict[str, Any]]] = {}
        for row in rows:
            if cells is None or row["cell"] in cells:
                by_cell.setdefault(row["cell"], []).append(row)
        result = {}
        for cell, cell_rows in by_cell.items():
            weights: Dict[str, float] = {}
            for age, row in enumerate(cell_rows[:window]):
                weights[row["level"]] = weights.get(row["level"], 0.0) + max(1, row["evidence"]) * decay ** age
            total = sum(weights.values())
            level = max(weights, key=lambda lvl: (weights[lvl], scale_rank(lvl)))
            result[cell] = ProfileCell(cell, level, round(total, 2), len(cell_rows), total >= threshold)
        return result

    def open_uptake(self) -> List[Dict[str, Any]]:
        return self._db.rows("SELECT * FROM uptake WHERE status = 'open' ORDER BY introduced_ts")

    def settle_uptake(self, trace_id: str, entries: Sequence[Mapping[str, Any]], window: int) -> None:
        now = time.time()
        with self._db.transaction():
            for entry in entries:
                term = str(entry.get("term", "")).strip().lower()
                if not term:
                    continue
                existing = self._db.one("SELECT * FROM uptake WHERE term = ?", (term,))
                if entry.get("status") == "introduced" and existing is None:
                    self._db.execute(
                        "INSERT INTO uptake (term, introduced_trace, introduced_ts, status, checks, updated_ts) "
                        "VALUES (?,?,?,'open',0,?)",
                        (term, trace_id, now, now),
                    )
                elif existing and existing["status"] == "open" and existing["introduced_trace"] != trace_id:
                    checks = existing["checks"] + 1
                    status = "seen" if entry.get("status") == "seen" else ("lapsed" if checks >= window else "open")
                    self._db.execute(
                        "UPDATE uptake SET status = ?, checks = ?, updated_ts = ? WHERE term = ?", (status, checks, now, term)
                    )

    def add_kind_trace(self, template: str, kind: str, session: str, trace: KindTrace) -> None:
        self._db.execute(
            "INSERT INTO kind_history (trace_id, template, kind, session, human_role, zombie, outcome_ok, floors_ok, ts) "
            "VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT DO NOTHING",
            (trace.trace_id, template, kind, session, trace.human_role, trace.zombie, trace.outcome_ok,
             trace.floors_ok, trace.ts or time.time()),
        )

    def kind_traces(self, template: str, kind: str, limit: int, since: float = 0.0) -> List[KindTrace]:
        rows = self._db.rows(
            "SELECT * FROM kind_history WHERE template = ? AND kind = ? AND ts > ? ORDER BY n DESC LIMIT ?",
            (template, kind, since, limit),
        )
        return [
            KindTrace(r["trace_id"], r["human_role"], bool(r["zombie"]), bool(r["outcome_ok"]), bool(r["floors_ok"]), r["ts"])
            for r in rows
        ]

    def add_proposal(self, proposal: Proposal) -> Proposal:
        now = time.time()
        self._db.execute(
            "INSERT INTO proposals (id, template, kind, type, status, rationale, evidence, notified, created_ts, updated_ts) "
            "VALUES (?,?,?,?,?,?,?,?,?,?)",
            (proposal.id, proposal.template, proposal.kind, proposal.type, proposal.status, proposal.rationale,
             json.dumps(proposal.evidence), proposal.notified, now, now),
        )
        return Proposal(**{**proposal.__dict__, "created_ts": now})

    def proposals(self, statuses: Optional[Sequence[str]] = None, template: Optional[str] = None,
                  kind: Optional[str] = None) -> List[Proposal]:
        clauses: List[str] = []
        params: List[Any] = []
        if statuses:
            clauses.append(f"status IN ({marks(statuses)})")
            params.extend(statuses)
        if template:
            clauses.append("template = ?")
            params.append(template)
        if kind:
            clauses.append("kind = ?")
            params.append(kind)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        return [
            Proposal(r["id"], r["template"], r["kind"], r["type"], r["status"], r["rationale"],
                     json.loads(r["evidence"]) if isinstance(r["evidence"], str) else r["evidence"],
                     bool(r["notified"]), r["created_ts"])
            for r in self._db.rows(f"SELECT * FROM proposals {where} ORDER BY created_ts", tuple(params))
        ]

    def proposal(self, proposal_id: str) -> Optional[Proposal]:
        return next((p for p in self.proposals() if p.id == proposal_id), None)

    def set_proposal(self, proposal_id: str, *, status: Optional[str] = None, notified: Optional[bool] = None) -> None:
        if status is not None:
            self._db.execute("UPDATE proposals SET status = ?, updated_ts = ? WHERE id = ?", (status, time.time(), proposal_id))
        if notified is not None:
            self._db.execute("UPDATE proposals SET notified = ? WHERE id = ?", (notified, proposal_id))

    def export(self) -> Dict[str, Any]:
        return {table: self._db.rows(f"SELECT * FROM {table}") for table in TABLES}

    def forget(self) -> None:
        with self._db.transaction():
            for table in TABLES:
                self._db.execute(f"DELETE FROM {table}")
