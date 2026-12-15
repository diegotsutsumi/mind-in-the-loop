"""Read-only views of the sessions and the record for `mitl ui` and `mitl watch`; they run inside the runtime.

Requests are `{"op": "view", "view": <name>, ...}`. Answers are `{"data": ...}`, or `{"error": <message>, "code": <code>}`
with code `unknown_session` when the session does not exist and `bad_request` when the request is malformed.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Mapping

from . import paths, session
from .orchestrator import Orchestrator

REASONING = ("decision", "cognition_reading", "outcome_reading")
DETAIL_CHARS = 160


class UnknownSession(Exception):
    pass


class BadRequest(Exception):
    pass


def _exists(key: str) -> bool:
    return paths.is_session_key(key) and (paths.session_dir(key) / "state.json").is_file()


def _captured(key: str) -> bool:
    return paths.is_session_key(key) and (paths.session_dir(key) / "events.duckdb").is_file()


def _session_key(request: Mapping[str, Any], check: Callable[[str], bool]) -> str:
    key = request.get("session")
    if not isinstance(key, str) or not check(key):
        raise UnknownSession(f"No session {key!r}.")
    return key


def sessions(o: Orchestrator, request: Mapping[str, Any]) -> List[Dict[str, Any]]:
    states = sorted((session.load(k) for k in session.all_keys() if paths.is_session_key(k)), key=lambda s: -s.updated)
    return [{"key": s.key, "on": s.on, "updated": s.updated} for s in states]


def traces(o: Orchestrator, request: Mapping[str, Any]) -> List[Dict[str, Any]]:
    key = _session_key(request, _exists)
    if not _captured(key):
        return []
    with o.reading(key) as store:
        return [
            {
                "id": t.id, "state": t.state, "kind_of_work": t.kind_of_work, "phase": t.phase,
                "moves": [{"id": m.id, "kind": m.kind, "practice": m.practice, "status": m.status, "text": m.text}
                          for m in reversed(store.moves(trace_id=t.id))],
                "annotations": [{"type": a.type, "by": a.by, "body": a.body} for a in store.annotations(t.id, REASONING)],
            }
            for t in store.traces()
        ]


def record(o: Orchestrator, request: Mapping[str, Any]) -> Dict[str, Any]:
    return record_for(o, session.load(_session_key(request, _exists)))


def record_for(o: Orchestrator, state: session.SessionState) -> Dict[str, Any]:
    template = o.template(state)
    evaluation = o.spec["evaluation"]["profile"]
    profile = o.record.profile(template.id, decay=evaluation["decay_per_trace"], threshold=evaluation["evidence_threshold"],
                               window=evaluation["window"])
    kinds = []
    for kind in template.kinds:
        history = o.record.kind_traces(template.id, kind["id"], 20)
        if history:
            kinds.append({"kind": kind["id"], "role": template.human_role(kind["id"]), "traces": len(history),
                          "zombies": sum(t.zombie for t in history)})
    return {
        "template": template.id,
        "cells": [{"cell": c, "level": p.level, "weight": p.weight, "readings": p.readings, "settled": p.settled}
                  for c, p in sorted(profile.items())],
        "uptake": [u["term"] for u in o.record.open_uptake()],
        "kinds": kinds,
    }


def _clip(text: str) -> str:
    line = " ".join(text.split())
    return line if len(line) <= DETAIL_CHARS else line[:DETAIL_CHARS - 1] + "…"


def feed(o: Orchestrator, request: Mapping[str, Any]) -> Dict[str, Any]:
    """What happened since the caller's cursors: events in, agent stages, moves out.

    It reads only the sessions the runtime is serving, since new events reach a store only through the runtime, and
    opens no store. Without cursors (null), every session starts at its current end, so watching shows only what
    comes next. With cursors, a session the caller has no cursor for, or whose store is behind its cursor because it
    was forgotten and captured again, is reported from its start. The cursors of released sessions that still exist
    are handed back unchanged.
    """
    cursors = request.get("cursors")
    if cursors is not None and not isinstance(cursors, dict):
        raise BadRequest("cursors must be null or an object of session key to cursor.")
    first = cursors is None
    items: List[Dict[str, Any]] = []
    out: Dict[str, Dict[str, int]] = {k: v for k, v in (cursors or {}).items() if isinstance(v, dict) and _exists(k)}
    for key in sorted(o.serving()):
        with o.reading(key) as store:
            seen = out.get(key)
            out[key] = end = store.cursor()
            if first:
                items.append({"session": key, "flow": "watch", "label": "watching", "detail": f"{end['events']} events so far"})
                continue
            if seen is None or any(int(seen.get(part, 0)) > end[part] for part in end):
                seen = {}
                items.append({"session": key, "flow": "watch", "label": "watching", "detail": "from its start"})
            items += [{"session": key, "flow": "in", "label": f"{e.actor}/{e.kind}", "detail": _clip(e.content)}
                      for e in store.events(after_seq=int(seen.get("events", 0)))]
            items += [{"session": key, "flow": "stage", "label": a.by, "detail": a.type + (f" on {a.trace_id}" if a.trace_id else "")}
                      for a in store.annotations(skip=int(seen.get("annotations", 0)))]
            items += [{"session": key, "flow": "out", "label": f"{m.kind} move {m.id}", "detail": _clip(f"{m.practice}: {m.text}")}
                      for m in store.moves(skip=int(seen.get("moves", 0)))]
    return {"cursors": out, "items": items}


VIEWS: Mapping[str, Callable[[Orchestrator, Mapping[str, Any]], Any]] = {
    "sessions": sessions, "traces": traces, "record": record, "feed": feed,
}


def handle(o: Orchestrator, request: Mapping[str, Any]) -> Dict[str, Any]:
    view = VIEWS.get(str(request.get("view")))
    try:
        if view is None:
            raise BadRequest(f"Unknown view {request.get('view')!r}; expected one of {', '.join(VIEWS)}.")
        return {"data": view(o, request)}
    except UnknownSession as exc:
        return {"error": str(exc), "code": "unknown_session"}
    except BadRequest as exc:
        return {"error": str(exc), "code": "bad_request"}
