from __future__ import annotations

import contextlib
import io
import json
import threading
import urllib.error
import urllib.request
from http.server import HTTPServer
from typing import Any, Iterator
from unittest import mock

from mitl import cli, paths, ui, watch
from mitl.domain import Event, Move
from mitl.store import SessionStore
from tests.helpers import IsolatedHome


def _move(key: str, trace_id: str, move_id: str, text: str) -> Move:
    return Move(id=move_id, session=key, trace_id=trace_id, kind="development", practice="generate_first",
                text=text, deliver_at="next_prompt", expires="next_delivery")


def _event(key: str, event_id: str, actor: Any, ts: str) -> Event:
    return Event(id=event_id, session=key, ts=ts, actor=actor, kind="message", content="hi")


class SessionsTest(IsolatedHome):
    def test_lists_nothing_before_any_session_exists(self):
        self.assertEqual(ui._list_sessions(), [])

    def test_lists_every_session_with_its_trace_count(self):
        busy = SessionStore("busy")
        busy.open_trace("debugging", "open")
        busy.open_trace("design", "closed")
        busy.close()
        SessionStore("idle").close()

        listed = sorted(ui._list_sessions(), key=lambda s: s["key"])

        self.assertEqual(listed, [{"key": "busy", "traces": 2}, {"key": "idle", "traces": 0}])

    def test_ignores_stray_files_in_the_sessions_folder(self):
        SessionStore("only").close()
        (paths.sessions_dir() / "notes.txt").write_text("x")

        self.assertEqual([s["key"] for s in ui._list_sessions()], ["only"])


class SessionTracesTest(IsolatedHome):
    def setUp(self) -> None:
        super().setUp()
        store = SessionStore("k")
        self.first = store.open_trace("debugging", "open", phase="explore")
        self.second = store.open_trace(None, "closed")
        store.enqueue(_move("k", self.first.id, "mv_old", "Ask for the risk list first."))
        store.enqueue(_move("k", self.first.id, "mv_new", "Name the hypothesis before testing it."))
        store.annotate(self.first.id, "decision", "recommender@1", {"act": "move", "why": "skipped hypothesis"})
        store.annotate(self.first.id, "cognition_reading", "evaluator@1", {"level": "low"})
        store.annotate(self.first.id, "outcome_reading", "evaluator@1", {"result": "ok"})
        store.annotate(self.first.id, "situation", "evaluator@1", {"hidden": True})
        store.close()

    def test_returns_each_trace_with_its_state(self):
        traces = ui._session_traces("k")

        self.assertEqual([(t["id"], t["state"], t["kind_of_work"], t["phase"]) for t in traces],
                         [(self.first.id, "open", "debugging", "explore"), (self.second.id, "closed", None, None)])

    def test_lists_a_traces_moves_newest_first(self):
        first = ui._session_traces("k")[0]

        self.assertEqual([m["id"] for m in first["moves"]], ["mv_new", "mv_old"])
        self.assertEqual(first["moves"][0]["text"], "Name the hypothesis before testing it.")
        self.assertEqual(first["moves"][0]["status"], "pending")

    def test_shows_only_decisions_and_readings_as_reasoning(self):
        first = ui._session_traces("k")[0]

        self.assertEqual([(a["type"], a["by"]) for a in first["annotations"]],
                         [("decision", "recommender@1"), ("cognition_reading", "evaluator@1"),
                          ("outcome_reading", "evaluator@1")])
        self.assertEqual(first["annotations"][0]["body"], {"act": "move", "why": "skipped hypothesis"})

    def test_a_trace_without_moves_or_reasoning_has_empty_lists(self):
        second = ui._session_traces("k")[1]

        self.assertEqual((second["moves"], second["annotations"]), ([], []))


@contextlib.contextmanager
def _serving() -> Iterator[str]:
    server = HTTPServer(("127.0.0.1", 0), ui.Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def _get(url: str) -> tuple[int, str, bytes]:
    with urllib.request.urlopen(url, timeout=5) as res:
        return res.status, res.headers["Content-Type"], res.read()


class HandlerTest(IsolatedHome):
    def test_serves_the_page_at_the_root(self):
        with _serving() as base:
            status, kind, body = _get(base + "/")

        self.assertEqual((status, kind), (200, "text/html; charset=utf-8"))
        self.assertEqual(body, ui.HTML_PAGE.encode())

    def test_serves_the_session_list_as_json(self):
        SessionStore("k").close()

        with _serving() as base:
            status, kind, body = _get(base + "/api/sessions")

        self.assertEqual((status, kind), (200, "application/json"))
        self.assertEqual(json.loads(body), {"sessions": [{"key": "k", "traces": 0}]})

    def test_serves_a_sessions_traces_as_json(self):
        store = SessionStore("k")
        trace = store.open_trace("design", "open")
        store.close()

        with _serving() as base:
            _, _, body = _get(base + "/api/session/k/traces")

        self.assertEqual([t["id"] for t in json.loads(body)["traces"]], [trace.id])

    def test_answers_not_found_for_other_paths(self):
        with _serving() as base:
            for path in ("/nope", "/api/session/k", "/api/session/k/moves"):
                with self.subTest(path=path), self.assertRaises(urllib.error.HTTPError) as caught:
                    _get(base + path)
                self.assertEqual(caught.exception.code, 404)


class UiStartTest(IsolatedHome):
    def test_skips_a_busy_port_and_opens_the_browser_on_the_bound_one(self):
        bound = []

        def fake_server(address, handler):
            if address[1] == 8765:
                raise OSError("in use")
            bound.append(address)
            server = mock.Mock()
            server.serve_forever.side_effect = KeyboardInterrupt
            return server

        with mock.patch.object(ui, "HTTPServer", side_effect=fake_server), \
                mock.patch.object(ui.webbrowser, "open") as opened, \
                contextlib.redirect_stdout(io.StringIO()) as out:
            code = ui.start()

        self.assertEqual(code, 0)
        self.assertEqual(bound, [("127.0.0.1", 8766)])
        self.assertIn("http://127.0.0.1:8766/", out.getvalue())
        opened.assert_called_once_with("http://127.0.0.1:8766/")

    def test_fails_when_no_port_in_its_range_is_free(self):
        with mock.patch.object(ui, "HTTPServer", side_effect=OSError("in use")), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            code = ui.start()

        self.assertEqual(code, 1)
        self.assertIn("Failed to bind UI server", out.getvalue())


class WatchTest(IsolatedHome):
    def _one_frame(self) -> str:
        with mock.patch.object(watch.time, "sleep", side_effect=KeyboardInterrupt), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(watch.start(), 0)
        return out.getvalue()

    def test_says_so_when_there_are_no_sessions(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(watch.start(), 0)

        self.assertIn("No sessions found", out.getvalue())

    def test_shows_each_sessions_latest_event(self):
        store = SessionStore("busy")
        store.append_events([_event("busy", "ev_1", "person", "2026-12-14T10:00:00"),
                             _event("busy", "ev_2", "assistant", "2026-12-14T10:00:05")])
        store.close()
        SessionStore("idle").close()

        frame = self._one_frame()

        busy = next(line for line in frame.splitlines() if line.startswith("busy"))
        self.assertEqual(busy.split(), ["busy", "assistant", "message", "2026-12-14T10:00:05"])
        self.assertRegex(frame, r"(?m)^idle\s+<no events>$")
        self.assertIn("Watch stopped.", frame)

    def test_marks_a_session_it_cannot_read(self):
        SessionStore("broken").close()

        with mock.patch.object(watch, "SessionStore", side_effect=OSError("locked")):
            frame = self._one_frame()

        self.assertRegex(frame, r"(?m)^broken\s+error$")


class CliTest(IsolatedHome):
    def test_ui_and_watch_commands_start_their_views(self):
        for command, module in (("ui", ui), ("watch", watch)):
            with self.subTest(command=command), mock.patch.object(module, "start", return_value=0) as started:
                self.assertEqual(cli.main([command]), 0)
                started.assert_called_once_with()
