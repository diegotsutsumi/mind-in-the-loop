from __future__ import annotations

import asyncio
import logging
import time
from contextlib import contextmanager
from dataclasses import dataclass, replace
from typing import Any, Callable, Dict, Iterator, List, Mapping, Optional, Sequence

from . import SPEC_VERSION, config, session, steering, steward
from .agents import evaluator, recommender, tracer
from .agents.runner import AgentCall, AgentFailed, ModelCaller, run_agent
from .domain import LEVELS, Event, Move, MoveKind
from .guard import MoveCandidate
from .guard import check as guard_check
from .record import KindTrace, Record
from .spec import SpecPack, Template, load_spec, load_template
from .store import SessionStore, Trace, new_id

log = logging.getLogger("mitl.orchestrator")

LIVE_STATES = ("open", "closing", "delegated")
RECENT_UNASSIGNED = 10


def _sentence_tail(text: str) -> str:
    starts_acronym = len(text) > 1 and text[1].isupper()
    return text if starts_acronym or not text else text[0].lower() + text[1:]


@dataclass(frozen=True)
class SteerResult:
    context: str
    notices: List[str]


class Orchestrator:
    """Runs Tracer, Evaluator, Recommender and the guard in a fixed order, one lane per session."""

    def __init__(self, caller: ModelCaller, record: Record, spec: Optional[SpecPack] = None,
                 store_factory: Callable[[str], SessionStore] = SessionStore):
        self.caller = caller
        self.record = record
        self.spec = spec or load_spec(SPEC_VERSION)
        self._store_factory = store_factory
        self._stores: Dict[str, SessionStore] = {}
        self._lanes: Dict[str, asyncio.Lock] = {}
        self._model_slots: Optional[asyncio.Semaphore] = None

    # plumbing
    def store(self, key: str) -> SessionStore:
        if key not in self._stores:
            self._stores[key] = self._store_factory(key)
        return self._stores[key]

    def serving(self) -> List[str]:
        """Keys of the sessions whose stores the runtime holds open."""
        return list(self._stores)

    @contextmanager
    def reading(self, key: str) -> Iterator[SessionStore]:
        """The session's store for a read: the open one, or one opened for this read alone."""
        if key in self._stores:
            yield self._stores[key]
            return
        store = self._store_factory(key)
        try:
            yield store
        finally:
            store.close()

    def release(self, key: str) -> None:
        store = self._stores.pop(key, None)
        if store is not None:
            store.close()

    def lane(self, key: str) -> asyncio.Lock:
        return self._lanes.setdefault(key, asyncio.Lock())

    def _settings(self, state: session.SessionState) -> Mapping[str, Any]:
        return config.resolve(state.cwd)

    def template(self, state: session.SessionState) -> Template:
        settings = self._settings(state)
        return load_template(state.template or settings["template"], settings.get("overrides", {}))

    def level_for(self, state: session.SessionState, template: Template, trace: Optional[Trace]) -> str:
        if state.level in LEVELS:
            return str(state.level)
        kind = template.kind(trace.kind_of_work) if trace else None
        if kind is None:
            return "standard"
        if trace and trace.phase and trace.phase in kind.get("phases", {}):
            return str(kind["phases"][trace.phase])
        return str(kind.get("engagement", "standard"))

    async def _call(self, call: AgentCall, check, settings: Mapping[str, Any], role: str) -> Mapping[str, Any]:
        call = replace(call, effort=settings["effort"][role])
        if self._model_slots is None:
            self._model_slots = asyncio.Semaphore(int(config.DEFAULTS["max_concurrent_model_calls"]))
        queued = time.monotonic()
        async with self._model_slots:
            started = time.monotonic()
            try:
                output = await run_agent(self.caller, call, check)
            except AgentFailed as exc:
                log.warning("%s agent failed after %.1fs: %s", exc.agent, time.monotonic() - started,
                            "; ".join(exc.problems[:5]))
                raise
            log.info("%s agent (%s, effort %s) answered in %.1fs after %.1fs waiting for a model slot",
                     call.agent, call.model, call.effort or "default", time.monotonic() - started, started - queued)
            return output

    def _provenance(self, agent: str, model: str, template: Template, store: SessionStore, uses: Sequence[str] = ()) -> Dict[str, Any]:
        return {"instruction": f"{agent}@{self.spec.version}", "model": model, "spec": self.spec.version,
                "template": template.ref, "uses": list(uses), "last_seq": store.last_seq()}

    # ingest
    def ingest(self, key: str, events: Sequence[Event]) -> List[Event]:
        return self.store(key).append_events(events)

    # full path
    async def full_path(self, key: str, closing_all: bool = False) -> None:
        async with self.lane(key):
            state = session.load(key)
            if not state.on:
                return
            store = self.store(key)
            template = self.template(state)
            settings = self._settings(state)
            await self._trace(store, template, settings)
            if closing_all:
                with store.transaction():
                    for trace in store.traces(["open", "delegated", "candidate"]):
                        store.set_trace(trace.id, state="closing" if trace.state != "candidate" else "dropped")
            for trace in store.traces(LIVE_STATES):
                await self._evaluate_and_recommend(key, store, template, state, settings, trace)
            if closing_all:
                steering.expire_session(store)

    async def _trace(self, store: SessionStore, template: Template, settings: Mapping[str, Any]) -> None:
        checkpoint = store.checkpoint("tracer")
        fresh = store.events(after_seq=checkpoint)
        if not fresh:
            return
        earlier = store.unassigned_events(checkpoint, RECENT_UNASSIGNED)
        new = earlier + fresh
        open_traces = store.traces(["open", "delegated"])
        recent = {t.id: store.events(ids=store.trace_event_ids(t.id)[-6:]) for t in open_traces}
        model = settings["models"]["tracer"]
        call = tracer.build_call(spec=self.spec, template=template, model=model,
                                 timeout_s=settings["model_timeout_s"]["tracer"],
                                 new_events=new, open_traces=open_traces, recent_by_trace=recent,
                                 earlier_ids=[e.id for e in earlier])
        try:
            output = await self._call(call, tracer.make_check(template, new, open_traces), settings, "tracer")
        except AgentFailed as exc:
            store.annotate(None, "error", "runner", {"agent": "tracer", "problems": exc.problems})
            return
        with store.transaction():
            self._apply_tracer(store, template, output, new, model)
            store.set_checkpoint("tracer", fresh[-1].seq or store.last_seq())

    def _apply_tracer(self, store: SessionStore, template: Template, output: Mapping[str, Any],
                      new: Sequence[Event], model: str) -> None:
        provenance = self._provenance("tracer", model, template, store)
        store.annotate(None, "trace.boundary", "tracer", {
            "action": "pass", "events": [e.id for e in new],
            "traces": [{"ref": i["ref"], "action": i["action"], "kind": i["kind_of_work"], "why": i["why"]} for i in output["traces"]],
        }, provenance)
        for item in output["traces"]:
            kind_id = item["kind_of_work"]
            if item["ref"].startswith("new"):
                gated_off = item["action"] == "drop" or item["gate"]["suggested"] == "off" or kind_id is None
                state = "dropped" if gated_off else ("delegated" if template.human_role(kind_id) == "delegated" else "open")
                trace = store.open_trace(kind_id, state, item["phase"])
            else:
                current = store.trace(item["ref"])
                if current is None:
                    continue
                trace = current
                updates: Dict[str, Any] = {}
                if item["action"] == "close":
                    updates["state"] = "closing"
                elif item["action"] == "drop":
                    updates["state"] = "dropped"
                    steering.expire_for_trace(store, trace.id)
                if item["phase"] and item["phase"] != trace.phase:
                    updates["phase"] = item["phase"]
                if updates:
                    store.set_trace(trace.id, **updates)
            assigned = store.assign_events(trace.id, item["event_ids"])
            store.annotate(trace.id, "trace.boundary", "tracer", {"action": item["action"], "why": item["why"]}, provenance)
            store.annotate(trace.id, "trace.kind", "tracer", {"kind_of_work": kind_id, "phase": item["phase"]}, provenance)
            store.annotate(trace.id, "trace.gate", "tracer", item["gate"], provenance)
            spans = tracer.attribution([e for e in new if e.id in assigned], output["attribution"])
            store.annotate(trace.id, "attribution", "tracer",
                           {"spans": [{"event": s.event, "label": s.label, "note": s.note} for s in spans]}, provenance)

    def _labels(self, store: SessionStore, trace_id: str) -> Dict[str, str]:
        labels: Dict[str, str] = {}
        for annotation in store.annotations(trace_id, ["attribution"]):
            labels.update({span["event"]: span["label"] for span in annotation.body["spans"]})
        return labels

    async def _evaluate_and_recommend(self, key: str, store: SessionStore, template: Template,
                                      state: session.SessionState, settings: Mapping[str, Any], trace: Trace) -> None:
        events = store.events(ids=store.trace_event_ids(trace.id))
        labels = self._labels(store, trace.id)
        evidence = [e for e in events if labels.get(e.id) == "person"]
        context = [e for e in events if labels.get(e.id) != "person"]
        closing = trace.state == "closing"
        delegated = trace.state == "delegated" or (closing and template.human_role(trace.kind_of_work) == "delegated")
        newest = max((e.seq or 0 for e in events), default=0)
        fresh = [e for e in (events if delegated else evidence) if (e.seq or 0) > trace.evaluated_seq]
        if not fresh and not closing:
            return

        model = settings["models"]["evaluator"]
        demand = template.demand(trace.kind_of_work)
        delivered = [{"id": m.id, "practice": m.practice, "text": m.text}
                     for m in store.moves(["delivered"], trace_id=trace.id)]
        disputes = [a.body for a in store.annotations(trace.id, ["dispute"])]
        call = evaluator.build_call(
            spec=self.spec, template=template, kind_id=str(trace.kind_of_work), model=model,
            timeout_s=settings["model_timeout_s"]["evaluator"], evidence=evidence, context=context,
            profile=self.record.profile(template.id, list(demand)), open_uptake=self.record.open_uptake(),
            moves=delivered, disputes=disputes, closing=closing, floors_only=delegated,
        )
        try:
            output = await self._call(call, evaluator.make_check(template, str(trace.kind_of_work), evidence, delegated),
                                     settings, "evaluator")
        except AgentFailed as exc:
            store.annotate(trace.id, "error", "runner", {"agent": "evaluator", "problems": exc.problems})
            return
        if not delegated:
            output = evaluator.expand(output, list(demand))

        attribution_ids = [a.id for a in store.annotations(trace.id, ["attribution"])]
        provenance = self._provenance("evaluator", model, template, store, attribution_ids)
        with store.transaction():
            written = self._store_evaluation(store, trace, output, provenance, delegated)
            store.set_trace(trace.id, evaluated_seq=newest)
            self._queue_floor_flags(store, template, trace, output["floor_check"])
            if delegated and not closing:
                self._ensure_delegated_move(store, trace)

        floors_at_risk = any(f["status"] in steward.FLOOR_BAD for f in output["floor_check"])
        if closing:
            self._close(key, store, template, trace, delegated)
        if delegated or floors_at_risk:
            return
        await self._recommend(store, template, state, settings, trace, written, closing)

    def _store_evaluation(self, store: SessionStore, trace: Trace, output: Mapping[str, Any],
                          provenance: Mapping[str, Any], delegated: bool) -> List[str]:
        if delegated:
            return [
                store.annotate(trace.id, "floor_check", "evaluator", {"floors": output["floor_check"]}, provenance).id,
                store.annotate(trace.id, "outcome_reading", "evaluator",
                               {"status": "delegated", "outcome_ok": output["outcome_ok"], "why": output["why"]}, provenance).id,
            ]
        bodies = [
            ("operations", {"tags": output["operations"], "unread": output["unread"]}),
            ("cognition_reading", {"blind": output["blind_reading"], "reconcile": output["reconcile"]}),
            ("floor_check", {"floors": output["floor_check"]}),
            ("outcome_reading", output["outcome_reading"]),
            ("case_2x2", {"cells": output["case_2x2"]}),
            ("situation", output["situation"]),
            ("markers", {"markers": output["markers"]}),
            ("uptake", {"terms": output["uptake"]}),
            ("move_effect", {"moves": output["move_effect"]}),
        ]
        return [store.annotate(trace.id, type_, "evaluator", body, provenance).id for type_, body in bodies]

    def _queue_floor_flags(self, store: SessionStore, template: Template, trace: Trace,
                           floor_check: Sequence[Mapping[str, Any]]) -> None:
        floors = {c["id"]: c for c in template.floors(trace.kind_of_work)}
        flagged = {m.practice + ":" + m.text for m in store.moves(trace_id=trace.id) if m.kind == "floor"}
        for floor in floor_check:
            criterion = floors.get(floor["criterion"])
            if floor["status"] not in steward.FLOOR_BAD or criterion is None:
                continue
            text = (f"Before this work goes out, tell the person plainly that one required check is not met yet: "
                    f"{_sentence_tail(criterion['what'])}.")
            if "floor_flag:" + text in flagged:
                continue
            store.enqueue(Move(id=new_id("mv"), session=store.key, trace_id=trace.id, kind="floor", practice="floor_flag",
                               text=text, deliver_at="next_tool", expires="trace_close"))

    def _ensure_delegated_move(self, store: SessionStore, trace: Trace) -> None:
        live = store.moves(["pending", "delivered"], trace_id=trace.id)
        if not any(m.kind == "delegated" for m in live):
            store.enqueue(Move(id=new_id("mv"), session=store.key, trace_id=trace.id, kind="delegated",
                               practice="delegated_work", text=steward.DELEGATED_MOVE,
                               deliver_at="next_prompt", expires="trace_close"))

    def _close(self, key: str, store: SessionStore, template: Template, trace: Trace, delegated: bool) -> None:
        latest = {t: store.latest(trace.id, t) for t in
                  ("cognition_reading", "floor_check", "outcome_reading", "case_2x2", "situation", "uptake")}
        floor_rows = latest["floor_check"].body["floors"] if latest["floor_check"] else []
        markers = [m for a in store.annotations(trace.id, ["markers"]) for m in a.body["markers"]]
        cases = latest["case_2x2"].body["cells"] if latest["case_2x2"] else []
        with store.transaction():
            store.set_trace(trace.id, state="closed")
            store.annotate(trace.id, "trace.boundary", "orchestrator", {"action": "closed"})
            steering.expire_for_trace(store, trace.id)
        if trace.kind_of_work is None:
            return
        if delegated:
            kind_trace = KindTrace(trace.id, "delegated", False, bool(latest["outcome_reading"] and
                                   latest["outcome_reading"].body.get("outcome_ok")), steward.floors_ok(floor_rows))
        else:
            if latest["cognition_reading"]:
                self.record.add_readings(template.id, trace.kind_of_work, key, trace.id,
                                         latest["cognition_reading"].body["blind"])
            if latest["uptake"]:
                self.record.settle_uptake(trace.id, latest["uptake"].body["terms"],
                                          int(self.spec["evaluation"]["uptake_window_traces"]))
            kind_trace = KindTrace(
                trace.id, "engaged",
                steward.is_zombie_trace(self.spec, latest["situation"].body if latest["situation"] else None, cases, markers),
                steward.outcome_ok(latest["outcome_reading"].body if latest["outcome_reading"] else None, cases),
                steward.floors_ok(floor_rows),
            )
        self.record.add_kind_trace(template.id, trace.kind_of_work, key, kind_trace)
        proposal = steward.review_kind(self.spec, self.record, template, trace.kind_of_work)
        if proposal is not None:
            self.record.add_proposal(proposal)
            store.annotate(trace.id, "proposal", "steward",
                           {"proposal": proposal.id, "type": proposal.type, "kind": proposal.kind, "rationale": proposal.rationale})

    async def _recommend(self, store: SessionStore, template: Template, state: session.SessionState,
                         settings: Mapping[str, Any], trace: Trace, evaluation_ids: Sequence[str], closing: bool,
                         new_prompt: Optional[str] = None, fast: bool = False) -> None:
        level = self.level_for(state, template, trace)
        situation = store.latest(trace.id, "situation")
        if level == "light" or state.paused:
            return
        if situation and situation.body.get("primary") == "deadline_critical" and not closing:
            return
        reading = store.latest(trace.id, "cognition_reading")
        cases = store.latest(trace.id, "case_2x2")
        disputed = self._disputed_cells(store, trace.id, reading.id if reading else None)
        found = recommender.candidates(
            self.spec, template.demand(trace.kind_of_work),
            reading.body["blind"] if reading else [], cases.body["cells"] if cases else [],
            reading.body["reconcile"] if reading else [], disputed,
        )
        if not found:
            return
        live = store.moves(["pending", "delivered", "held"], trace_id=trace.id)
        standing = [{"id": m.id, "text": m.text} for m in live if m.kind == "standing"]
        pending = next((m for m in reversed(live) if m.status in ("pending", "held") and m.kind == "development"), None)
        recent = [{"id": m.id, "practice": m.practice, "text": m.text, "status": m.status}
                  for m in store.moves(trace_id=trace.id)[-5:]]
        model = settings["models"]["recommender_fast" if fast else "recommender"]
        markers = store.latest(trace.id, "markers")
        call = recommender.build_call(
            spec=self.spec, template=template, kind_id=trace.kind_of_work, model=model,
            timeout_s=settings["model_timeout_s"]["recommender_fast" if fast else "recommender"], level=level,
            situation=situation.body if situation else {}, markers=markers.body["markers"] if markers else [],
            found=found, standing=standing, recent=recent,
            closing=closing, new_prompt=new_prompt,
            pending={"id": pending.id, "text": pending.text, "practice": pending.practice} if pending else None,
        )
        try:
            output = await self._call(call, recommender.make_check(self.spec, found, fast, pending is not None,
                                                                    [s["id"] for s in standing]),
                                      settings, "recommender_fast" if fast else "recommender")
        except AgentFailed as exc:
            store.annotate(trace.id, "error", "runner", {"agent": "recommender", "problems": exc.problems})
            return
        stale = fast and self.lane(store.key).locked()
        provenance = self._provenance("recommender", model, template, store, evaluation_ids)
        decision = store.annotate(trace.id, "decision", "recommender", {
            **output, "level": level, "fast_path": fast, "stale_inputs": stale,
            "situation": situation.body.get("primary") if situation else None,
            "case": next((c.case for c in found if c.cell == output["target_cell"]), None),
            "candidates": [c.cell for c in found],
        }, provenance)
        with store.transaction():
            for move_id in output["lift"]:
                steering.lift(store, move_id)
            if fast and pending is not None:
                if output["decision"] == "none":
                    store.set_move_status(pending.id, "superseded")
                    steering.note(store, pending, "superseded",
                                  "the new prompt makes this move no longer fit; the fast path returned none")
                elif output["decision"] == "keep":
                    store.set_move_status(pending.id, "kept")
            if output["decision"] != "move":
                return
            kind: MoveKind = "standing" if output["standing"] else "development"
            candidate = MoveCandidate(output["move"].strip(), str(output["practice"]), kind, trace.id)
            trace_text = "\n".join(e.content for e in store.events(ids=store.trace_event_ids(trace.id)))
            violations = guard_check(candidate, spec=self.spec, level=level, trace_text=trace_text,
                                     development_moves_so_far=store.development_moves_count(trace.id))
            if violations:
                store.annotate(trace.id, "guard", "guard", {"decision": decision.id, "move": candidate.text,
                                                            "violations": violations})
                return
            store.enqueue(Move(
                id=new_id("mv"), session=store.key, trace_id=trace.id, kind=kind, practice=candidate.practice,
                text=candidate.text, deliver_at="next_prompt" if closing else output["deliver_at"],
                expires="next_delivery" if closing else output["expires"], decision_id=decision.id,
                status="kept" if fast and kind == "development" else "pending",
            ))
            if fast and pending is not None:
                store.set_move_status(pending.id, "superseded")
                steering.note(store, pending, "superseded", "replaced by a move the fast path chose for this prompt")

    @staticmethod
    def _disputed_cells(store: SessionStore, trace_id: str, reading_id: Optional[str]) -> List[str]:
        if reading_id is None:
            return []
        return [str(d.body.get("cell")) for d in store.annotations(trace_id, ["dispute"])
                if d.body.get("annotation") == reading_id and d.body.get("cell")]

    # fast path and delivery
    async def steer(self, key: str, point: str, prompt: Optional[str], budget_ms: int) -> SteerResult:
        state = session.load(key)
        if not state.on:
            return SteerResult("", [])
        loop = asyncio.get_running_loop()
        deadline = loop.time() + budget_ms / 1000
        store = self.store(key)
        settings = self._settings(state)
        template = self.template(state)
        parts: List[str] = []
        if point == "prompt" and state.preamble_due:
            parts.append(steering.PREAMBLE)
            session.save(session.SessionState(**{**state.__dict__, "preamble_due": False}))
        if point == "prompt" and prompt and settings["fast_path"] and not state.paused:
            trace = next((t for t in reversed(store.traces(["open"])) if store.latest(t.id, "cognition_reading")), None)
            if trace is not None and self.level_for(state, template, trace) != "light":
                task = asyncio.ensure_future(self._recommend(store, template, state, settings, trace, [], False,
                                                             new_prompt=prompt, fast=True))
                try:
                    await asyncio.wait_for(asyncio.shield(task), max(0.0, deadline - loop.time()))
                except asyncio.TimeoutError:
                    log.info("fast path over budget for %s; its move waits for the next delivery point", key)
                except Exception:
                    log.exception("fast path failed for %s", key)
        shadow = bool(state.shadow if state.shadow is not None else settings["shadow"])
        delivery = steering.take(store, "prompt" if point == "prompt" else "tool", shadow=shadow,
                                 paused=state.paused, floors_only=False,
                                 standing_resend_every=settings.get("standing_resend_every", 3))
        if delivery.moves:
            parts.append(delivery.render())
        return SteerResult("\n\n".join(parts), self._notices() if point == "prompt" else [])

    def _notices(self) -> List[str]:
        notices = []
        for proposal in self.record.proposals(["open"]):
            if not proposal.notified:
                notices.append(f"Mind in the Loop proposal {proposal.id}: {proposal.rationale} "
                               f"Accept with /mitl proposals accept {proposal.id}, or dismiss it.")
                self.record.set_proposal(proposal.id, notified=True)
        return notices

    # switch off
    def drop_open(self, key: str) -> None:
        store = self.store(key)
        with store.transaction():
            for trace in store.traces(["open", "closing", "delegated", "candidate"]):
                store.set_trace(trace.id, state="dropped")
                store.annotate(trace.id, "trace.boundary", "orchestrator", {"action": "dropped", "why": "switched off"})
            steering.expire_session(store)
