"""`/mitl` commands that read or change the event store and record; they run inside the runtime."""
from __future__ import annotations

import json
import shutil
import time
from typing import List

from . import config, paths, session, steering, steward
from .orchestrator import Orchestrator
from .spec import SpecError


def run(orchestrator: Orchestrator, key: str, argv: List[str]) -> str:
    name, args = argv[0], argv[1:]
    handler = {
        "status": _status, "why": _why, "trace": _trace, "record": _record, "proposals": _proposals,
        "lift": _lift, "dispute": _dispute, "export": _export, "forget": _forget,
    }.get(name)
    if handler is None:
        return f"Unknown command '{name}'. Try /mitl help."
    try:
        return handler(orchestrator, key, args)
    except SpecError as exc:
        return str(exc)


def _status(o: Orchestrator, key: str, args: List[str]) -> str:
    state = session.load(key)
    if not state.on:
        return "Mind in the Loop is off for this session."
    store = o.store(key)
    template = o.template(state)
    lines = [
        f"Mind in the Loop: on · level {state.level or 'auto (template)'} · template {template.ref}"
        + (" · paused" if state.paused else "") + (" · shadow" if state.shadow else ""),
        f"Events captured: {store.last_seq()}",
    ]
    for trace in store.traces():
        if trace.state in ("dropped",):
            continue
        lines.append(f"  trace {trace.id}: {trace.kind_of_work or '?'} · {trace.state}"
                     + (f" · phase {trace.phase}" if trace.phase else "")
                     + f" · level {o.level_for(state, template, trace)}")
    for move in store.moves(["pending", "delivered"]):
        if move.status == "pending" or move.kind in steering.STANDING_KINDS:
            lines.append(f"  {move.status} {move.kind} move {move.id} ({move.practice}): {move.text}")
    passes = [a for a in store.annotations(types=["trace.boundary"]) if a.trace_id is None]
    if passes:
        last = passes[-1].body
        opened = ", ".join(f"{t['action']} {t['kind'] or '?'}" for t in last["traces"]) or "no cognitively demanding work yet"
        lines.append(f"Last tracer pass over {len(last['events'])} event(s): {opened}")
    errors = store.annotations(types=["error"])[-3:]
    lines.extend(f"  error: {e.body.get('agent')}: {str(e.body.get('problems'))[:160]}" for e in errors)
    open_proposals = o.record.proposals(["open"])
    if open_proposals:
        lines.append(f"Open proposals: {len(open_proposals)} (see /mitl proposals)")
    return "\n".join(lines)


def _why(o: Orchestrator, key: str, args: List[str]) -> str:
    store = o.store(key)
    moves = store.moves()
    move = next((m for m in moves if m.id == args[0]), None) if args else (moves[-1] if moves else None)
    if move is None:
        return "No move found."
    lines = [f"Move {move.id} · {move.kind} · {move.practice} · {move.status}", f"  \"{move.text}\""]
    decision = store.annotation(move.decision_id) if move.decision_id else None
    if decision:
        body = decision.body
        lines += [
            f"  target {body.get('target_cell')} · case {body.get('case')} · situation {body.get('situation')} · level {body.get('level')}",
            f"  why: {body.get('why')}",
        ]
        lines += [f"  rejected {r['practice']}: {r['why']}" for r in body.get("rejected", [])]
        reading = store.latest(move.trace_id, "cognition_reading") if move.trace_id else None
        if reading:
            for cell in reading.body["blind"]:
                lines.append(f"  reading {cell['cell']}: {cell['level']} ({cell['evidence']} evidence) {cell['quote'][:80]!r}")
    elif move.kind == "floor":
        lines.append("  A procedural floor was at risk; floors are flagged at every level.")
    elif move.kind == "delegated":
        lines.append("  This kind of work is delegated in your template overrides.")
    return "\n".join(lines)


def _trace(o: Orchestrator, key: str, args: List[str]) -> str:
    store = o.store(key)
    traces = store.traces()
    trace = next((t for t in traces if t.id == args[0]), None) if args else (traces[-1] if traces else None)
    if trace is None:
        return "No trace found."
    lines = [f"Trace {trace.id} · {trace.kind_of_work} · {trace.state}"]
    for event in store.events(ids=store.trace_event_ids(trace.id)):
        lines.append(f"  [{event.id}] {event.actor}/{event.kind}: {event.content[:200]!r}")
    for annotation in store.annotations(trace.id):
        lines.append(f"  {annotation.id} {annotation.type} by {annotation.by}: {json.dumps(annotation.body)[:300]}")
    return "\n".join(lines)


def _record(o: Orchestrator, key: str, args: List[str]) -> str:
    state = session.load(key)
    template = o.template(state)
    evaluation = o.spec["evaluation"]["profile"]
    profile = o.record.profile(template.id, decay=evaluation["decay_per_trace"], threshold=evaluation["evidence_threshold"],
                               window=evaluation["window"])
    lines = [f"Your record for {template.id} (private; never sent to the working agent)"]
    lines += [f"  {cell}: {p.level} · weight {p.weight} · {p.readings} readings{'' if p.settled else ' · not settled'}"
              for cell, p in sorted(profile.items())] or ["  No closed traces yet."]
    uptake = o.record.open_uptake()
    if uptake:
        lines.append("Open uptake checks: " + ", ".join(u["term"] for u in uptake))
    for kind in template.kinds:
        history = o.record.kind_traces(template.id, kind["id"], 20)
        if history:
            zombies = sum(t.zombie for t in history)
            lines.append(f"  {kind['id']} ({template.human_role(kind['id'])}): {len(history)} closed traces, "
                         f"{zombies} accepted without engagement")
    return "\n".join(lines)


def _proposals(o: Orchestrator, key: str, args: List[str]) -> str:
    if len(args) >= 2 and args[0] in ("accept", "dismiss"):
        proposal = o.record.proposal(args[1])
        if proposal is None or proposal.status != "open":
            return f"No open proposal {args[1]}."
        if args[0] == "dismiss":
            o.record.set_proposal(proposal.id, status="dismissed")
            return f"Dismissed {proposal.id}."
        change = steward.override_for(proposal)

        def apply(current):
            overrides = current.setdefault("overrides", {}).setdefault(proposal.template, {})
            overrides[proposal.kind] = {**overrides.get(proposal.kind, {}), **change}
            return current

        config.update_user(apply)
        o.record.set_proposal(proposal.id, status="accepted")
        return (f"Accepted {proposal.id}: {proposal.kind} now {change} in your sessions "
                f"(saved in {paths.user_config()}). Share it with the template's authors if it should hold for everyone.")
    proposals = o.record.proposals()
    if not proposals:
        return "No proposals yet. They appear when a kind of work shows a pattern of zombie engagement."
    return "\n".join(f"{p.id} · {p.status} · {p.type} {p.template}/{p.kind}: {p.rationale}" for p in proposals)


def _lift(o: Orchestrator, key: str, args: List[str]) -> str:
    if not args:
        return "Usage: /mitl lift <move id>"
    store = o.store(key)
    with store.transaction():
        move = steering.lift(store, args[0])
    return f"Lifted {args[0]}." if move else f"No standing move {args[0]}."


def _dispute(o: Orchestrator, key: str, args: List[str]) -> str:
    if len(args) < 3:
        return "Usage: /mitl dispute <annotation id> <cell> <reason>"
    store = o.store(key)
    annotation = store.annotation(args[0])
    if annotation is None:
        return f"No annotation {args[0]} in this session."
    dispute = store.annotate(annotation.trace_id, "dispute", "person",
                             {"annotation": annotation.id, "cell": args[1], "reason": " ".join(args[2:]), "ts": time.time()})
    return f"Recorded dispute {dispute.id}. The next reading treats it as evidence; no move targets {args[1]} until then."


def _export(o: Orchestrator, key: str, args: List[str]) -> str:
    target = paths.home() / "exports" / f"record-{int(time.time())}.json"
    paths.ensure_private_dir(target.parent)
    target.write_text(json.dumps(o.record.export(), indent=2, default=str), encoding="utf-8")
    target.chmod(0o600)
    return f"Exported your record to {target}."


def _forget(o: Orchestrator, key: str, args: List[str]) -> str:
    scope = args[0] if args else "session"
    if scope not in ("session", "all"):
        return "Usage: /mitl forget [session|all]"
    keys = session.all_keys() if scope == "all" else [key]
    for k in keys:
        o.release(k)
        shutil.rmtree(paths.session_dir(k), ignore_errors=True)
    if scope == "all":
        o.record.forget()
        return "Deleted every session store and your whole record."
    return "Deleted this session's traces, annotations and moves. Mind in the Loop is now off for it."
