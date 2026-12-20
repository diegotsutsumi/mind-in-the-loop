from __future__ import annotations

import asyncio
import json
import re
import unittest
from typing import Any, Dict, List, Optional

from mitl import commands_runtime, config, session, spool, steering
from mitl.domain import Event, Move
from mitl.orchestrator import Orchestrator
from mitl.record import Record
from mitl.server import Runtime
from mitl.spec import load_spec
from tests.helpers import IsolatedHome, StubCaller
from tests.script import MOVE, Script, _block

SPEC = load_spec()
class PipelineCase(IsolatedHome):
    def setUp(self) -> None:
        super().setUp()
        config.update_user(lambda c: {**c, "fast_path": False})
        self.script = Script()
        self.caller = StubCaller({"tracer": self.script.tracer, "evaluator": self.script.evaluator,
                                  "recommender": self.script.recommender})
        self.record = Record()
        self.orch = Orchestrator(self.caller, self.record, SPEC)
        self.key = "claude-code-test"
        session.save(session.SessionState(key=self.key, on=True))
        self.n = 0

    def tearDown(self) -> None:
        for key in list(self.orch._stores):
            self.orch.release(key)
        self.record.close()
        super().tearDown()

    def turn(self, person: str, ai: str) -> None:
        self.n += 1
        self.orch.ingest(self.key, [
            Event(id=f"ev_p{self.n}", session=self.key, ts="t", actor="person", kind="message", content=person),
            Event(id=f"ev_a{self.n}", session=self.key, ts="t", actor="ai", kind="message", content=ai),
        ])
        asyncio.run(self.orch.full_path(self.key))

    def steer(self, point: str = "prompt", prompt: Optional[str] = None, budget_ms: int = 2000):
        return asyncio.run(self.orch.steer(self.key, point, prompt, budget_ms))

    @property
    def store(self):
        return self.orch.store(self.key)

    def close_trace(self) -> None:
        self.script.tracer_action = "close"
        self.turn("ship it", "Merged.")
        self.script.tracer_action = "open"


class FullPathTest(PipelineCase):
    def test_rubber_stamp_review_gets_a_move_at_the_next_prompt(self):
        config.update_user(lambda c: {**c, "fast_path": True})
        self.turn("Summarise this PR for me.", "It adds retry with exponential backoff to the payment client.")
        self.assertEqual(self.caller.agents(), ["tracer", "evaluator", "recommender"])
        [trace] = self.store.traces(["open"])
        types = [a.type for a in self.store.annotations(trace.id)]
        for expected in ("trace.boundary", "attribution", "cognition_reading", "case_2x2", "situation", "decision"):
            self.assertIn(expected, types)
        decision = self.store.latest(trace.id, "decision")
        self.assertEqual(decision.provenance["instruction"], f"recommender@{SPEC.version}")
        self.assertTrue(decision.provenance["uses"])

        first = self.steer(prompt="ok")
        self.assertIn("Mind in the Loop is on", first.context)
        self.assertIn(MOVE, first.context)
        self.assertIn('practice="', first.context)
        second = self.steer()
        self.assertNotIn(MOVE, second.context)
        self.assertNotIn("Mind in the Loop is on", second.context)

    def test_each_agent_gets_only_its_own_brief_and_ai_text_is_never_evidence(self):
        self.turn("Summarise this PR for me.", "It adds retry with exponential backoff.")
        self.assertEqual({c.agent for c in self.caller.calls}, {"tracer", "evaluator", "recommender"})
        for call in self.caller.calls:
            self.assertIn(f'<BRIEF agent="{call.agent}" spec="{SPEC.version}">\n{SPEC.briefs[call.agent]}', call.system)
            for other in {"tracer", "evaluator", "recommender"} - {call.agent}:
                self.assertNotIn(SPEC.briefs[other], call.system)
            self.assertNotIn("# Mind in the Loop: Foundations", call.system)
            self.assertNotIn("## References", call.system)
        evaluation = next(c for c in self.caller.calls if c.agent == "evaluator")
        self.assertNotIn("exponential backoff", json.dumps(_block(evaluation.prompt, "EVIDENCE")))
        self.assertIn("exponential backoff", evaluation.prompt.split("<CONTEXT_NOT_EVIDENCE>", 1)[1])
        recommendation = next(c for c in self.caller.calls if c.agent == "recommender")
        self.assertNotIn("PROFILE", recommendation.prompt)

    def test_floor_at_risk_is_flagged_before_tools_even_at_light(self):
        session.save(session.SessionState(key=self.key, on=True, level="light"))
        self.script.floor_status = "at_risk"
        self.turn("Merge it.", "Merging now.")
        self.assertNotIn("recommender", self.caller.agents())
        delivered = self.steer("tool")
        self.assertIn("required check is not met yet", delivered.context)
        self.assertIn("not met yet: CI green", delivered.context)
        self.assertIn("floor_flag", delivered.context)

    def test_light_level_sends_no_development_moves(self):
        session.save(session.SessionState(key=self.key, on=True, level="light"))
        self.turn("Summarise this PR.", "Summary.")
        self.assertNotIn("recommender", self.caller.agents())

    def test_deadline_critical_defers_development_moves(self):
        self.script.situation = "deadline_critical"
        self.turn("Summarise this PR, we ship in an hour.", "Summary.")
        self.assertNotIn("recommender", self.caller.agents())

    def test_tracer_pass_is_recorded_and_earlier_events_can_join_a_later_trace(self):
        self.script.no_work = True
        self.turn("Summarise this PR for me.", "It adds retries.")
        self.script.no_work = False
        self.turn("ok looks fine. Draft an approval comment.", "LGTM.")
        tracer_calls = [c for c in self.caller.calls if c.agent == "tracer"]
        self.assertIn('"earlier_unassigned": true', tracer_calls[1].prompt.replace("True", "true"))
        opened = [t for t in self.store.traces() if t.state == "open"]
        self.assertEqual(len(opened), 1)
        self.assertEqual(self.store.trace_event_ids(opened[0].id)[:1], ["ev_p1"])
        passes = [a for a in self.store.annotations(types=["trace.boundary"]) if a.trace_id is None]
        self.assertEqual(len(passes), 2)
        self.assertIn("Last tracer pass", commands_runtime.run(self.orch, self.key, ["status"]))

    def test_gate_off_drops_the_trace_unread(self):
        self.script.gate = "off"
        self.turn("Bump lodash patch version.", "Done.")
        self.assertEqual(self.caller.agents(), ["tracer"])
        self.assertEqual([t.state for t in self.store.traces()], ["dropped"])

    def test_switching_off_drops_open_traces_and_stops_all_work(self):
        self.turn("Summarise this PR.", "Summary.")
        self.orch.drop_open(self.key)
        session.save(session.SessionState(key=self.key, on=False))
        calls = len(self.caller.calls)
        self.turn("ok ship it", "Merged.")
        self.assertEqual(len(self.caller.calls), calls)
        self.assertEqual({t.state for t in self.store.traces()}, {"dropped"})
        self.assertEqual(self.steer().context, "")

    def test_invalid_evaluator_output_is_retried_then_recorded_as_error(self):
        self.script.evaluator_fails = True
        self.turn("Summarise this PR.", "Summary.")
        self.assertEqual(self.caller.agents().count("evaluator"), 2)
        self.assertNotIn("recommender", self.caller.agents())
        errors = self.store.annotations(types=["error"])
        self.assertEqual(errors[0].body["agent"], "evaluator")

    def test_every_agent_call_is_timed_in_the_runtime_log(self):
        with self.assertLogs("mitl.orchestrator", level="INFO") as logs:
            self.turn("Summarise this PR for me.", "It adds retry with exponential backoff.")
        timed = [line for line in logs.output if "answered in" in line]
        self.assertEqual({line.split(":")[2].split()[0] for line in timed}, {"tracer", "evaluator", "recommender"})

    def test_agent_failures_are_logged_for_the_runtime_log(self):
        self.script.evaluator_fails = True
        with self.assertLogs("mitl.orchestrator", level="WARNING") as logs:
            self.turn("Summarise this PR.", "Summary.")
        self.assertTrue(any("evaluator" in line for line in logs.output), logs.output)

    def test_guard_drops_moves_that_leak_readings(self):
        self.script.move = "Their Decide × Argument reading is poor, so ask for reasons."
        self.turn("Summarise this PR.", "Summary.")
        self.assertEqual(self.store.moves(), [])
        [guarded] = self.store.annotations(types=["guard"])
        self.assertIn("reading", " ".join(guarded.body["violations"]))

    def test_per_trace_limit_at_standard(self):
        for _ in range(4):
            self.script.tracer_action = "continue"
            self.turn("ok", "next")
        self.assertLessEqual(self.store.development_moves_count(self.store.traces(["open"])[0].id), 2)

    def test_shadow_mode_computes_but_never_delivers(self):
        config.update_user(lambda c: {**c, "fast_path": True})
        session.save(session.SessionState(key=self.key, on=True, shadow=True))
        self.turn("Summarise this PR.", "Summary.")
        self.assertNotIn(MOVE, self.steer(prompt="ok").context)
        self.assertEqual([m.status for m in self.store.moves()], ["shadow"])

    def test_fast_path_keeps_or_replaces_the_pending_move(self):
        config.update_user(lambda c: {**c, "fast_path": True})
        self.turn("Summarise this PR.", "Summary.")
        delivered = self.steer(prompt="ok draft an approval")
        self.assertIn(MOVE, delivered.context)
        fast = self.store.annotations(types=["decision"])[-1]
        self.assertTrue(fast.body["fast_path"])
        self.script.fast_decision = "move"
        self.script.move = "Ask the engineer which test would fail if the retry double-charged."
        self.script.practice_override = "press_for_clarification"
        self.assertIn("which test would fail", self.steer(prompt="and post it").context)

    def test_fast_path_none_supersedes_the_pending_move(self):
        config.update_user(lambda c: {**c, "fast_path": True})
        self.turn("Summarise this PR.", "Summary.")
        self.script.fast_decision = "none"
        result = self.steer(prompt="the exception is fine, it was a one-off")
        self.assertNotIn(MOVE, result.context)
        [move] = [m for m in self.store.moves() if m.kind == "development"]
        self.assertEqual(move.status, "superseded")
        [note] = [a for a in self.store.annotations(types=["delivery"]) if a.body.get("status") == "superseded"]
        self.assertIn("fast path", note.body["detail"])

    def test_pending_move_is_held_when_the_fast_path_is_off(self):
        self.turn("Summarise this PR.", "Summary.")
        result = self.steer(prompt="ok draft an approval")
        self.assertNotIn(MOVE, result.context)
        [move] = [m for m in self.store.moves() if m.kind == "development"]
        self.assertEqual(move.status, "held")
        [note] = [a for a in self.store.annotations(types=["delivery"]) if a.body.get("status") == "held"]
        self.assertIn("fast path", note.body["detail"])

    def test_each_agent_runs_at_its_configured_effort(self):
        config.update_user(lambda c: {**c, "fast_path": True, "effort": {"evaluator": "low", "recommender_fast": "medium"}})
        self.turn("Summarise this PR.", "Summary.")
        self.steer(prompt="ok draft an approval")
        efforts = {(call.agent, call.effort) for call in self.caller.calls}
        self.assertEqual(efforts, {("tracer", None), ("evaluator", "low"), ("recommender", None), ("recommender", "medium")})

    def test_disputed_cell_is_not_steered_until_reread(self):
        self.turn("Summarise this PR.", "Summary.")
        trace = self.store.traces(["open"])[0]
        reading = self.store.latest(trace.id, "cognition_reading")
        text = commands_runtime.run(self.orch, self.key, ["dispute", reading.id, "reason.argument", "I", "ran", "it"])
        self.assertIn("Recorded dispute", text)
        self.assertNotIn("reason.argument", self.orch._disputed_cells(self.store, trace.id, "other"))
        self.assertEqual(self.orch._disputed_cells(self.store, trace.id, reading.id), ["reason.argument"])


class PacingTest(PipelineCase):
    """AC3: a standing move is re-sent at most once every standing_resend_every prompts.
    AC4: the same practice is not delivered on two consecutive prompts."""

    def _move(self, move_id: str, kind: str, practice: str, status: str) -> Move:
        return Move(id=move_id, session=self.key, trace_id="t1", kind=kind, practice=practice,
                    text=f"{move_id} move", deliver_at="next_prompt", expires="trace_close", status=status)

    def test_same_practice_is_held_on_the_next_prompt(self):
        store = self.orch.store(self.key)
        store.enqueue(self._move("dev1", "development", "decide_first", "kept"))
        self.assertEqual(len(steering.take(store, "prompt", shadow=False, paused=False, floors_only=False).moves), 1)
        store.enqueue(self._move("dev2", "development", "decide_first", "kept"))
        self.assertEqual(len(steering.take(store, "prompt", shadow=False, paused=False, floors_only=False).moves), 0)
        [note] = [a for a in store.annotations(types=["delivery"]) if a.body.get("status") == "held" and a.body.get("move") == "dev2"]
        self.assertIn("practice", note.body["detail"])
        store.enqueue(self._move("dev3", "development", "generate_first", "kept"))
        self.assertEqual(len(steering.take(store, "prompt", shadow=False, paused=False, floors_only=False).moves), 1)

    def test_standing_move_is_paced_to_every_three_prompts(self):
        store = self.orch.store(self.key)
        store.enqueue(self._move("stand1", "standing", "decide_first", "pending"))
        self.assertEqual(len(steering.take(store, "prompt", shadow=False, paused=False, floors_only=False).moves), 1)
        self.assertEqual(len(steering.take(store, "prompt", shadow=False, paused=False, floors_only=False).moves), 0)
        self.assertEqual(len(steering.take(store, "prompt", shadow=False, paused=False, floors_only=False).moves), 0)
        self.assertEqual(len(steering.take(store, "prompt", shadow=False, paused=False, floors_only=False).moves), 1)


class RecencyOverrideTest(PipelineCase):
    """#39: a very strong move overrides recency, and recency breaks ties."""

    def _dev(self, move_id: str, practice: str, trace_id: str, status: str) -> Move:
        return Move(id=move_id, session=self.key, trace_id=trace_id, kind="development",
                    practice=practice, text=move_id, deliver_at="next_prompt",
                    expires="trace_close", status=status)

    def _gated(self, trace_id: str, suggested: str, criteria: list[str]) -> None:
        self.orch.store(self.key).annotate(trace_id, "trace.gate", "tracer",
                                           {"suggested": suggested, "criteria": criteria})

    def test_a_stronger_move_overrides_recency(self):
        store = self.orch.store(self.key)
        weak = store.open_trace("code-review", "open")
        self._gated(weak.id, "on", [])
        strong = store.open_trace("design", "open")
        self._gated(strong.id, "on", ["judgment_sensitive_quality"])
        # the weak move is older, the strong move newer: recency alone would pick the weak one
        store.enqueue(self._dev("weak", "decide_first", weak.id, "kept"))
        store.enqueue(self._dev("strong", "generate_first", strong.id, "kept"))
        delivery = steering.take(store, "prompt", shadow=False, paused=False, floors_only=False)
        self.assertEqual([m.id for m in delivery.moves], ["strong"])
        [superseded] = [m for m in store.moves() if m.id == "weak"]
        self.assertEqual(superseded.status, "superseded")

    def test_recency_breaks_ties(self):
        store = self.orch.store(self.key)
        older = store.open_trace("code-review", "open")
        self._gated(older.id, "on", [])
        newer = store.open_trace("code-review", "open")
        self._gated(newer.id, "on", [])
        store.enqueue(self._dev("old", "decide_first", older.id, "kept"))
        store.enqueue(self._dev("new", "generate_first", newer.id, "kept"))
        delivery = steering.take(store, "prompt", shadow=False, paused=False, floors_only=False)
        self.assertEqual([m.id for m in delivery.moves], ["new"])
        [superseded] = [m for m in store.moves() if m.id == "old"]
        self.assertEqual(superseded.status, "superseded")

    def test_an_off_gate_move_is_weaker_than_an_on_gate_move(self):
        store = self.orch.store(self.key)
        off = store.open_trace("code-review", "open")
        self._gated(off.id, "off", [])
        on = store.open_trace("design", "open")
        self._gated(on.id, "on", [])
        store.enqueue(self._dev("offmove", "decide_first", off.id, "kept"))
        store.enqueue(self._dev("onmove", "generate_first", on.id, "kept"))
        delivery = steering.take(store, "prompt", shadow=False, paused=False, floors_only=False)
        self.assertEqual([m.id for m in delivery.moves], ["onmove"])


class EngagementAsAutomationGrowsTest(PipelineCase):
    def zombie_reviews(self, count: int) -> None:
        for _ in range(count):
            self.turn("Summarise this PR.", "Summary.")
            self.close_trace()

    def test_closed_trace_updates_record_and_reflection_is_offered(self):
        self.zombie_reviews(1)
        self.assertEqual([t.state for t in self.store.traces()], ["closed"])
        profile = self.record.profile("software-engineering")
        self.assertEqual(profile["decide.argument"].level, "poor")
        self.assertEqual([u["term"] for u in self.record.open_uptake()], ["idempotent"])
        [history] = self.record.kind_traces("software-engineering", "code-review", 10)
        self.assertTrue(history.zombie and history.outcome_ok and history.floors_ok)

    def test_zombie_pattern_proposes_delegation_then_delegated_work_and_take_back(self):
        self.zombie_reviews(3)
        self.assertEqual(self.record.proposals(), [])
        self.zombie_reviews(1)
        [proposal] = self.record.proposals(["open"])
        self.assertEqual(proposal.type, "delegate")

        notice = self.steer()
        self.assertIn(proposal.id, " ".join(notice.notices))
        self.assertNotIn(proposal.rationale, notice.context)
        self.assertEqual(self.steer().notices, [])

        text = commands_runtime.run(self.orch, self.key, ["proposals", "accept", proposal.id])
        self.assertIn("Accepted", text)
        self.assertEqual(config.resolve()["overrides"]["software-engineering"]["code-review"]["human_role"], "delegated")

        self.caller.calls.clear()
        self.turn("Review this PR.", "Reviewed.")
        [trace] = self.store.traces(["delegated"])
        self.assertEqual(self.caller.agents(), ["tracer", "evaluator"])
        self.assertIn("delegated_work", self.steer().context)

        self.script.floor_status = "fail"
        self.close_trace()
        take_back = [p for p in self.record.proposals(["open"]) if p.type == "take_back"]
        self.assertEqual(len(take_back), 1)
        commands_runtime.run(self.orch, self.key, ["proposals", "accept", take_back[0].id])
        self.assertEqual(config.resolve()["overrides"]["software-engineering"]["code-review"]["human_role"], "engaged")

    def test_non_delegable_work_is_re_engaged_instead(self):
        self.script.kind = "postmortem"
        self.zombie_reviews(4)
        [proposal] = self.record.proposals(["open"])
        self.assertEqual(proposal.type, "re_engage")
        self.assertIn("Learning from failure", proposal.rationale)
        commands_runtime.run(self.orch, self.key, ["proposals", "accept", proposal.id])
        self.assertEqual(config.resolve()["overrides"]["software-engineering"]["postmortem"]["engagement"], "strong")

    def test_weak_outcomes_re_engage_rather_than_delegate(self):
        self.script.outcome = "no"
        self.zombie_reviews(4)
        [proposal] = self.record.proposals(["open"])
        self.assertEqual(proposal.type, "re_engage")

    def test_engaged_person_gets_no_proposal(self):
        self.script.situation = "exploring"
        self.zombie_reviews(5)
        self.assertEqual(self.record.proposals(), [])

    def test_dismissed_proposal_waits_for_new_evidence(self):
        self.zombie_reviews(4)
        [proposal] = self.record.proposals(["open"])
        commands_runtime.run(self.orch, self.key, ["proposals", "dismiss", proposal.id])
        self.zombie_reviews(3)
        self.assertEqual(self.record.proposals(["open"]), [])
        self.zombie_reviews(1)
        self.assertEqual(len(self.record.proposals(["open"])), 1)


class RuntimeTest(PipelineCase):
    def test_spool_ingest_steer_and_commands(self):
        config.update_user(lambda c: {**c, "fast_path": True})
        runtime = Runtime(self.orch, idle_exit_s=600)
        spool.append(self.key, [
            {"id": "ev_s1", "ts": "t", "actor": "person", "kind": "message", "content": "Summarise this PR.", "meta": {}},
            {"id": "ev_s2", "ts": "t", "actor": "ai", "kind": "message", "content": "Summary.", "meta": {}},
        ])

        async def flow() -> List[Dict[str, Any]]:
            replies = [await runtime.handle({"op": "ingest", "session": self.key, "trigger": "stop"})]
            await asyncio.gather(*runtime.tasks)
            replies.append(await runtime.handle({"op": "steer", "session": self.key, "point": "prompt", "prompt": "ok", "budget_ms": 500}))
            replies.append(await runtime.handle({"op": "command", "session": self.key, "argv": ["status"]}))
            replies.append(await runtime.handle({"op": "command", "session": self.key, "argv": ["why"]}))
            replies.append(await runtime.handle({"op": "command", "session": self.key, "argv": ["record"]}))
            replies.append(await runtime.handle({"op": "nope"}))
            return replies

        ingest, steer, status, why, record, bad = asyncio.run(flow())
        self.assertEqual(ingest, {"ok": True})
        self.assertIn(MOVE, steer["context"])
        self.assertIn("code-review", status["text"])
        self.assertIn("self_explanation", why["text"])
        self.assertIn("rejected incident_based_probing", why["text"])
        self.assertIn("never sent to the working agent", record["text"])
        self.assertIn("error", bad)
        self.assertEqual(self.store.last_seq(), 2)
        asyncio.run(runtime.handle({"op": "ingest", "session": self.key}))
        self.assertEqual(self.store.last_seq(), 2)

    def test_expired_moves_are_not_delivered_after_close(self):
        self.turn("Summarise this PR.", "Summary.")
        trace = self.store.traces(["open"])[0]
        with self.store.transaction():
            steering.expire_for_trace(self.store, trace.id)
        self.assertNotIn(MOVE, self.steer().context)
        self.assertTrue(re.search("expired", " ".join(m.status for m in self.store.moves())))


if __name__ == "__main__":
    unittest.main()
