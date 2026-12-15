from __future__ import annotations

import asyncio
import shutil
import subprocess
import sys
from typing import Any, Dict, List
from unittest import mock

from mitl import paths, session, views
from mitl.domain import Event, Move
from mitl.orchestrator import Orchestrator
from mitl.record import KindTrace, Record
from mitl.server import Runtime
from mitl.spec import load_spec
from mitl.store import SessionStore
from tests.helpers import IsolatedHome, StubCaller

SPEC = load_spec()


def _move(key: str, trace_id: str, move_id: str, text: str) -> Move:
    return Move(id=move_id, session=key, trace_id=trace_id, kind="development", practice="generate_first",
                text=text, deliver_at="next_prompt", expires="next_delivery")


def _event(key: str, event_id: str, content: str) -> Event:
    return Event(id=event_id, session=key, ts="t", actor="person", kind="message", content=content)


class ViewsCase(IsolatedHome):
    def setUp(self) -> None:
        super().setUp()
        self.record = Record()
        self.orch = Orchestrator(StubCaller({}), self.record, SPEC)

    def tearDown(self) -> None:
        for key in list(self.orch._stores):
            self.orch.release(key)
        self.record.close()
        super().tearDown()

    def view(self, name: str, **params: Any) -> Dict[str, Any]:
        return views.handle(self.orch, {"op": "view", "view": name, **params})

    def make_session(self, key: str, on: bool = True) -> SessionStore:
        session.save(session.SessionState(key=key, on=on))
        return SessionStore(key)


class SessionsViewTest(ViewsCase):
    def test_lists_sessions_newest_first_with_their_state(self):
        self.make_session("claude-code-older", on=False).close()
        self.make_session("claude-code-newer").close()

        listed = self.view("sessions")["data"]

        self.assertEqual([(s["key"], s["on"]) for s in listed], [("claude-code-newer", True), ("claude-code-older", False)])
        self.assertGreater(listed[0]["updated"], listed[1]["updated"])

    def test_a_session_turned_on_before_any_capture_is_listed_and_has_no_traces(self):
        session.save(session.SessionState(key="claude-code-fresh", on=True))

        self.assertEqual([s["key"] for s in self.view("sessions")["data"]], ["claude-code-fresh"])
        self.assertEqual(self.view("traces", session="claude-code-fresh")["data"], [])
        self.assertFalse((paths.session_dir("claude-code-fresh") / "events.duckdb").exists())

    def test_releases_the_file_of_a_session_it_only_read(self):
        self.make_session("claude-code-a").close()

        self.view("traces", session="claude-code-a")

        db = paths.session_dir("claude-code-a") / "events.duckdb"
        opened = subprocess.run([sys.executable, "-c", f"import duckdb; duckdb.connect({str(db)!r}).close()"],
                                capture_output=True, text=True, timeout=60)
        self.assertEqual(opened.returncode, 0, opened.stderr)


class TracesViewTest(ViewsCase):
    def setUp(self) -> None:
        super().setUp()
        store = self.make_session("claude-code-k")
        self.first = store.open_trace("debugging", "open", phase="explore")
        self.second = store.open_trace(None, "closed")
        store.enqueue(_move("claude-code-k", self.first.id, "mv_old", "Ask for the risk list first."))
        store.enqueue(_move("claude-code-k", self.first.id, "mv_new", "Name the hypothesis before testing it."))
        store.annotate(self.first.id, "decision", "recommender@1", {"act": "move", "why": "skipped hypothesis"})
        store.annotate(self.first.id, "cognition_reading", "evaluator@1", {"level": "low"})
        store.annotate(self.first.id, "outcome_reading", "evaluator@1", {"result": "ok"})
        store.annotate(self.first.id, "situation", "evaluator@1", {"hidden": True})
        store.close()

    def traces(self) -> List[Dict[str, Any]]:
        return self.view("traces", session="claude-code-k")["data"]

    def test_returns_each_trace_with_its_state(self):
        self.assertEqual([(t["id"], t["state"], t["kind_of_work"], t["phase"]) for t in self.traces()],
                         [(self.first.id, "open", "debugging", "explore"), (self.second.id, "closed", None, None)])

    def test_lists_a_traces_moves_newest_first(self):
        moves = self.traces()[0]["moves"]

        self.assertEqual([m["id"] for m in moves], ["mv_new", "mv_old"])
        self.assertEqual((moves[0]["text"], moves[0]["status"]), ("Name the hypothesis before testing it.", "pending"))

    def test_shows_only_decisions_and_readings_as_reasoning(self):
        annotations = self.traces()[0]["annotations"]

        self.assertEqual([(a["type"], a["by"]) for a in annotations],
                         [("decision", "recommender@1"), ("cognition_reading", "evaluator@1"), ("outcome_reading", "evaluator@1")])
        self.assertEqual(annotations[0]["body"], {"act": "move", "why": "skipped hypothesis"})

    def test_a_trace_without_moves_or_reasoning_has_empty_lists(self):
        second = self.traces()[1]

        self.assertEqual((second["moves"], second["annotations"]), ([], []))

    def test_reads_through_the_store_the_runtime_already_holds(self):
        held = self.orch.store("claude-code-k")

        self.assertEqual(len(self.traces()), 2)
        self.assertIs(self.orch._stores["claude-code-k"], held)
        self.assertEqual(len(held.traces()), 2)


class UnknownSessionTest(ViewsCase):
    def test_refuses_sessions_that_do_not_exist_without_creating_them(self):
        for key in ("claude-code-missing", "..", "../record", "a/b", "", None):
            for name in ("traces", "record"):
                with self.subTest(key=key, view=name):
                    self.assertEqual(self.view(name, session=key)["code"], "unknown_session")
        self.assertFalse(paths.sessions_dir().exists())
        self.assertFalse((paths.home() / "events.duckdb").exists())

    def test_answers_bad_request_for_an_unknown_view(self):
        reply = self.view("everything")

        self.assertEqual(reply["code"], "bad_request")
        self.assertIn("sessions", reply["error"])


class RecordViewTest(ViewsCase):
    def test_a_new_person_has_an_empty_record(self):
        self.make_session("claude-code-k").close()

        self.assertEqual(self.view("record", session="claude-code-k")["data"],
                         {"template": "software-engineering", "cells": [], "uptake": [], "kinds": []})

    def test_shows_the_profile_and_each_kinds_engagement(self):
        self.make_session("claude-code-k").close()
        self.record.add_readings("software-engineering", "design", "claude-code-k", "tr_1",
                                 [{"cell": "hypothesis", "level": "adequate", "evidence": 3}])
        self.record.add_kind_trace("software-engineering", "design", "claude-code-k", KindTrace("tr_1", "author", True, True, True))
        self.record.add_kind_trace("software-engineering", "design", "claude-code-k", KindTrace("tr_2", "author", False, True, True))

        data = self.view("record", session="claude-code-k")["data"]

        self.assertEqual(data["cells"], [{"cell": "hypothesis", "level": "adequate", "weight": 3.0, "readings": 1, "settled": True}])
        self.assertEqual([(k["kind"], k["traces"], k["zombies"]) for k in data["kinds"]], [("design", 2, 1)])


class FeedViewTest(ViewsCase):
    def feed(self, cursors: Any) -> Dict[str, Any]:
        return self.view("feed", cursors=cursors)["data"]

    def serve(self, key: str) -> SessionStore:
        self.make_session(key).close()
        return self.orch.store(key)

    def test_starts_at_the_end_then_reports_what_comes_next(self):
        store = self.serve("claude-code-k")
        store.append_events([_event("claude-code-k", "ev_1", "before watching")])

        first = self.feed(None)
        self.assertEqual([(i["session"], i["flow"], i["detail"]) for i in first["items"]],
                         [("claude-code-k", "watch", "1 events so far")])

        store.append_events([_event("claude-code-k", "ev_2", "Review   this\nPR please")])
        trace = store.open_trace("code-review", "open")
        store.annotate(trace.id, "cognition_reading", "evaluator@1", {"level": "low"})
        store.enqueue(_move("claude-code-k", trace.id, "mv_1", "Say what you expect to find first."))

        second = self.feed(first["cursors"])
        self.assertEqual([(i["flow"], i["label"], i["detail"]) for i in second["items"]], [
            ("in", "person/message", "Review this PR please"),
            ("stage", "evaluator@1", f"cognition_reading on {trace.id}"),
            ("out", "development move mv_1", "generate_first: Say what you expect to find first."),
        ])
        self.assertEqual(self.feed(second["cursors"])["items"], [])

    def test_reads_only_sessions_the_runtime_serves_and_opens_none(self):
        self.make_session("claude-code-idle").close()
        self.serve("claude-code-live")

        with mock.patch.object(self.orch, "_store_factory", side_effect=AssertionError("opened a store")):
            reply = self.feed(None)

        self.assertEqual(sorted(reply["cursors"]), ["claude-code-live"])

    def test_keeps_the_cursor_of_a_released_session_and_resumes_from_it(self):
        store = self.serve("claude-code-k")
        cursors = self.feed(None)["cursors"]
        self.orch.release("claude-code-k")

        held = self.feed(cursors)
        self.assertEqual((held["cursors"], held["items"]), (cursors, []))

        reopened = self.orch.store("claude-code-k")
        reopened.append_events([_event("claude-code-k", "ev_9", "while away")])
        self.assertEqual([i["detail"] for i in self.feed(held["cursors"])["items"]], ["while away"])
        del store

    def test_reports_a_session_that_starts_while_watching_from_its_start(self):
        cursors = self.feed(None)["cursors"]
        store = self.serve("claude-code-new")
        store.append_events([_event("claude-code-new", "ev_1", "first prompt")])
        trace = store.open_trace("code-review", "open")
        store.annotate(trace.id, "cognition_reading", "evaluator@1", {"level": "low"})

        items = self.feed(cursors)["items"]

        self.assertEqual([(i["flow"], i["detail"]) for i in items],
                         [("watch", "from its start"), ("in", "first prompt"), ("stage", f"cognition_reading on {trace.id}")])

    def test_reports_a_forgotten_and_recaptured_session_from_its_new_start(self):
        store = self.serve("claude-code-k")
        cursors = self.feed(None)["cursors"]
        store.append_events([_event("claude-code-k", f"ev_{n}", f"old {n}") for n in range(3)])
        cursors = self.feed(cursors)["cursors"]
        self.orch.release("claude-code-k")
        shutil.rmtree(paths.session_dir("claude-code-k"))

        recaptured = self.serve("claude-code-k")
        recaptured.append_events([_event("claude-code-k", "ev_new", "after forget")])

        self.assertEqual([i["detail"] for i in self.feed(cursors)["items"]], ["from its start", "after forget"])

    def test_drops_the_cursor_of_a_session_that_was_forgotten(self):
        self.serve("claude-code-k")
        cursors = self.feed(None)["cursors"]
        self.orch.release("claude-code-k")
        shutil.rmtree(paths.session_dir("claude-code-k"))

        self.assertEqual(self.feed(cursors)["cursors"], {})

    def test_drops_malformed_cursors(self):
        self.assertEqual(self.feed({"../x": {"events": 0}, "claude-code-k": 3})["cursors"], {})

    def test_clips_long_event_content(self):
        store = self.serve("claude-code-k")
        cursors = self.feed(None)["cursors"]
        store.append_events([_event("claude-code-k", "ev_1", "x" * 500)])

        detail = self.feed(cursors)["items"][0]["detail"]

        self.assertEqual(len(detail), views.DETAIL_CHARS)
        self.assertTrue(detail.endswith("…"))

    def test_rejects_cursors_that_are_not_an_object(self):
        self.assertEqual(self.view("feed", cursors=[1])["code"], "bad_request")


class RuntimeViewOpTest(ViewsCase):
    def test_the_runtime_answers_view_requests_without_counting_them_as_activity(self):
        self.make_session("claude-code-k").close()
        runtime = Runtime(self.orch, idle_exit_s=600)
        runtime.last_activity = 0.0

        reply = asyncio.run(runtime.handle({"op": "view", "view": "sessions"}))

        self.assertEqual([s["key"] for s in reply["data"]], ["claude-code-k"])
        self.assertEqual(runtime.last_activity, 0.0)


class StoreCursorTest(IsolatedHome):
    def test_cursor_marks_the_end_of_each_log_and_skip_reads_past_it(self):
        store = SessionStore("claude-code-k")
        trace = store.open_trace("design", "open")
        store.append_events([_event("claude-code-k", "ev_1", "a")])
        store.annotate(trace.id, "situation", "evaluator@1", {"n": 1})
        store.enqueue(_move("claude-code-k", trace.id, "mv_1", "one"))
        mark = store.cursor()
        store.annotate(trace.id, "situation", "evaluator@1", {"n": 2})
        store.enqueue(_move("claude-code-k", trace.id, "mv_2", "two"))

        self.assertEqual(mark, {"events": 1, "annotations": 1, "moves": 1})
        self.assertEqual([a.body for a in store.annotations(skip=mark["annotations"])], [{"n": 2}])
        self.assertEqual([m.id for m in store.moves(skip=mark["moves"])], ["mv_2"])
        store.close()
