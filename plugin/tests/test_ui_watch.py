from __future__ import annotations

import contextlib
import http.client
import io
import json
import os
import pathlib
import select
import shutil
import subprocess
import sys
import threading
from http.server import HTTPServer
from typing import Any, Dict, Iterator, List, Mapping, Optional, Tuple
from unittest import mock

from mitl import cli, client, ui, watch
from tests.helpers import IsolatedHome


class FakeRuntime:
    """Stands in for client.call: answers view requests from a script and records them."""

    def __init__(self, answers: Mapping[str, Any]):
        self.answers = answers
        self.requests: List[Dict[str, Any]] = []

    def __call__(self, payload: Mapping[str, Any], timeout_s: float, start_wait_s: float = 2.0) -> Dict[str, Any]:
        self.requests.append(dict(payload))
        answer = self.answers[payload["view"]]
        if isinstance(answer, Exception):
            raise answer
        return answer


@contextlib.contextmanager
def _serving(runtime: FakeRuntime) -> Iterator[Tuple[str, int]]:
    server = HTTPServer(("127.0.0.1", 0), ui.Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    with mock.patch.object(client, "call", runtime):
        thread.start()
        try:
            yield "127.0.0.1", server.server_port
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


def _get(address: Tuple[str, int], path: str, host: Optional[str] = None) -> Tuple[int, Mapping[str, str], bytes]:
    conn = http.client.HTTPConnection(*address, timeout=5)
    conn.putrequest("GET", path, skip_host=True)
    conn.putheader("Host", f"127.0.0.1:{address[1]}" if host is None else host)
    conn.endheaders()
    res = conn.getresponse()
    body = res.read()
    conn.close()
    return res.status, {k.lower(): v for k, v in res.getheaders()}, body


SESSIONS = {"data": [{"key": "claude-code-a b", "on": True, "updated": 1.0, "traces": 2}]}


class UiHandlerTest(IsolatedHome):
    def test_serves_the_page_files_with_headers_that_block_injected_content(self):
        files = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"), "/style.css": ("style.css", "text/css")}

        with _serving(FakeRuntime({})) as address:
            for path, (name, content_type) in files.items():
                with self.subTest(path=path):
                    status, headers, body = _get(address, path)
                    self.assertEqual((status, headers["content-type"]), (200, f"{content_type}; charset=utf-8"))
                    self.assertEqual(body, (ui.STATIC / name).read_bytes())
                    policy = headers["content-security-policy"]
                    for directive in ("default-src 'none'", "script-src 'self'", "style-src 'self'", "connect-src 'self'"):
                        self.assertIn(directive, policy)
                    self.assertNotIn("unsafe-inline", policy)
                    self.assertEqual(headers["x-content-type-options"], "nosniff")

    def test_the_page_loads_its_script_and_styles_from_its_own_files(self):
        page = (ui.STATIC / "index.html").read_text()

        self.assertIn('<script src="/app.js"></script>', page)
        self.assertIn('<link rel="stylesheet" href="/style.css">', page)
        self.assertNotIn("<style", page)
        self.assertNotIn("<script>", page)

    def test_the_page_never_parses_data_as_html(self):
        script = (ui.STATIC / "app.js").read_text()
        for sink in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write"):
            self.assertNotIn(sink, script)

    def test_serves_views_from_the_runtime(self):
        runtime = FakeRuntime({"sessions": SESSIONS, "traces": {"data": [{"id": "tr_1"}]}, "record": {"data": {"template": "t"}}})

        with _serving(runtime) as address:
            sessions = _get(address, "/api/sessions")
            traces = _get(address, "/api/sessions/claude-code-k/traces")
            record = _get(address, "/api/sessions/claude-code-k/record?x=1")

        self.assertEqual(json.loads(sessions[2]), {"sessions": SESSIONS["data"]})
        self.assertEqual(json.loads(traces[2]), {"traces": [{"id": "tr_1"}]})
        self.assertEqual(json.loads(record[2]), {"record": {"template": "t"}})
        self.assertEqual(runtime.requests, [
            {"op": "view", "view": "sessions"},
            {"op": "view", "view": "traces", "session": "claude-code-k"},
            {"op": "view", "view": "record", "session": "claude-code-k"},
        ])

    def test_decodes_session_keys_from_the_url(self):
        runtime = FakeRuntime({"traces": {"data": []}})

        with _serving(runtime) as address:
            status, _, _ = _get(address, "/api/sessions/claude-code-a%5Fb/traces")

        self.assertEqual(status, 200)
        self.assertEqual(runtime.requests[0]["session"], "claude-code-a_b")

    def test_refuses_malformed_session_keys_without_asking_the_runtime(self):
        runtime = FakeRuntime({})

        with _serving(runtime) as address:
            for key in ("..", "%2E%2E", "a%2Fb", "a%20b", "%00"):
                with self.subTest(key=key):
                    status, _, body = _get(address, f"/api/sessions/{key}/traces")
                    self.assertEqual(status, 404)
                    self.assertIn("No session", json.loads(body)["error"])

        self.assertEqual(runtime.requests, [])

    def test_refuses_requests_addressed_to_another_host(self):
        runtime = FakeRuntime({"sessions": SESSIONS})

        with _serving(runtime) as address:
            for host in (f"evil.example:{address[1]}", "127.0.0.1:1", "localhost", ""):
                with self.subTest(host=host):
                    status, _, body = _get(address, "/api/sessions", host=host)
                    self.assertEqual(status, 403)
                    self.assertNotIn(b"claude-code", body)
            allowed = _get(address, "/api/sessions", host=f"localhost:{address[1]}")

        self.assertEqual(allowed[0], 200)
        self.assertEqual(len(runtime.requests), 1)

    def test_answers_not_found_for_other_paths(self):
        with _serving(FakeRuntime({})) as address:
            for path in ("/nope", "/index.html", "/static/app.js", "/../ui.py", "/%2E%2E/ui.py",
                         "/api/sessions/k", "/api/sessions/k/moves", "/api/sessions/k/traces/x", "/api/session/k/traces"):
                with self.subTest(path=path):
                    self.assertEqual(_get(address, path)[0], 404)

    def test_says_what_went_wrong_when_the_runtime_cannot_answer(self):
        cases = [
            (client.RuntimeUnavailable("no socket"), 503, "mitl setup"),
            ({"error": "No session 'claude-code-k'.", "code": "unknown_session"}, 404, "No session"),
            ({"error": "disk I/O error"}, 502, "disk I/O error"),
            ({"error": "unknown op 'view'"}, 503, "Run `mitl stop`, then retry."),
        ]
        for answer, status, message in cases:
            with self.subTest(message=message), _serving(FakeRuntime({"traces": answer})) as address, \
                    self.assertLogs("mitl.ui", "INFO") if status != 404 else contextlib.nullcontext():
                got, _, body = _get(address, "/api/sessions/claude-code-k/traces")
                self.assertEqual(got, status)
                self.assertIn(message, json.loads(body)["error"])


class UiStartTest(IsolatedHome):
    def test_skips_busy_ports_and_opens_the_browser_on_the_bound_one(self):
        bound = []

        def fake_server(address, handler):
            if address[1] == 8765:
                raise OSError("in use")
            bound.append(address)
            server = mock.Mock(server_port=address[1])
            server.serve_forever.side_effect = KeyboardInterrupt
            return server

        with mock.patch.object(ui, "ThreadingHTTPServer", side_effect=fake_server), \
                mock.patch.object(ui.webbrowser, "open") as opened, \
                contextlib.redirect_stdout(io.StringIO()) as out:
            code = ui.start()

        self.assertEqual(code, 0)
        self.assertEqual(bound, [("127.0.0.1", 8766)])
        self.assertIn("http://127.0.0.1:8766/", out.getvalue())
        opened.assert_called_once_with("http://127.0.0.1:8766/")

    def test_prints_its_address_at_once_when_the_output_is_piped(self):
        launcher = pathlib.Path(__file__).resolve().parents[1] / "bin" / "mitl"
        env = {**os.environ, "BROWSER": "true"}
        with subprocess.Popen([sys.executable, "-I", str(launcher), "ui"], stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, env=env, text=True) as proc:
            try:
                ready, _, _ = select.select([proc.stdout], [], [], 10)
                first = proc.stdout.readline() if ready else ""
            finally:
                proc.terminate()
                proc.wait(10)
        self.assertRegex(first, r"running at http://127\.0\.0\.1:\d+/")

    def test_fails_with_advice_when_no_port_is_free(self):
        with mock.patch.object(ui, "ThreadingHTTPServer", side_effect=OSError("in use")), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            code = ui.start()

        self.assertEqual(code, 1)
        self.assertIn("No free port between 8765 and 8799", out.getvalue())

    def test_fails_with_advice_when_the_page_files_are_missing(self):
        ui.page.cache_clear()
        self.addCleanup(ui.page.cache_clear)
        with mock.patch.object(ui, "STATIC", pathlib.Path(self._home) / "gone"), \
                mock.patch.object(ui, "ThreadingHTTPServer", side_effect=AssertionError("bound a port")), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            code = ui.start()

        self.assertEqual(code, 1)
        self.assertIn("Reinstall the plugin", out.getvalue())

    def test_keeps_serving_the_page_it_started_with_when_the_files_change_on_disk(self):
        static = pathlib.Path(self._home) / "static"
        shutil.copytree(ui.STATIC, static)
        ui.page.cache_clear()
        self.addCleanup(ui.page.cache_clear)
        with mock.patch.object(ui, "STATIC", static):
            ui.page()
            shutil.rmtree(static)
            with _serving(FakeRuntime({})) as address:
                status, _, body = _get(address, "/app.js")

        self.assertEqual(status, 200)
        self.assertEqual(body, (ui.STATIC / "app.js").read_bytes())


def _item(flow: str, label: str, detail: str) -> Dict[str, str]:
    return {"session": "claude-code-k", "flow": flow, "label": label, "detail": detail}


class WatchTest(IsolatedHome):
    def run_watch(self, replies: List[Any], ticks: int, exit_code: int = 0) -> Tuple[str, str, List[Dict[str, Any]]]:
        sent: List[Dict[str, Any]] = []
        answers = iter(replies)

        def fake_request(payload, timeout_s):
            sent.append(json.loads(json.dumps(payload)))
            answer = next(answers)
            if isinstance(answer, Exception):
                raise answer
            return answer

        sleeps = iter([None] * (ticks - 1) + [KeyboardInterrupt()])

        def fake_sleep(_):
            step = next(sleeps)
            if step is not None:
                raise step

        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(client, "request", fake_request), mock.patch.object(watch.time, "sleep", fake_sleep), \
                mock.patch.object(client, "start_runtime", side_effect=AssertionError("watch started the runtime")), \
                contextlib.redirect_stderr(err):
            self.assertEqual(watch.start(out=out), exit_code)
        return out.getvalue(), err.getvalue(), sent

    def test_keeps_waiting_while_no_session_is_on(self):
        empty = {"data": {"cursors": {}, "items": []}}

        out, _, sent = self.run_watch([empty, empty, empty], ticks=3)

        self.assertEqual(len(sent), 3)
        self.assertIn("Watch stopped.", out)

    def test_prints_every_item_and_passes_the_cursors_back(self):
        replies = [
            {"data": {"cursors": {"claude-code-k": {"events": 1}}, "items": [_item("watch", "watching", "1 events so far")]}},
            {"data": {"cursors": {"claude-code-k": {"events": 3}}, "items": [
                _item("in", "person/message", "first"), _item("in", "ai/message", "second"),
                _item("stage", "tracer@1", "trace.boundary"), _item("out", "development move mv_1", "generate_first: think")]}},
        ]

        out, _, sent = self.run_watch(replies, ticks=2)

        self.assertEqual([r["cursors"] for r in sent], [None, {"claude-code-k": {"events": 1}}])
        rows = [line.split(None, 1)[1] for line in out.splitlines() if "claude-code-k" in line]
        self.assertEqual(len(rows), 5)
        for expected in ("first", "second", "trace.boundary", "generate_first: think", "← out", "→ in", "· stage"):
            self.assertIn(expected, out)

    def test_reports_an_unreachable_runtime_once_and_recovers(self):
        down = client.RuntimeUnavailable("no socket")
        replies = [down, down, {"data": {"cursors": {}, "items": [_item("in", "person/message", "hello")]}}]

        out, err, _ = self.run_watch(replies, ticks=3)

        self.assertEqual(err.count("not running"), 1)
        self.assertIn("Runtime is back.", out)
        self.assertIn("hello", out)

    def test_shows_runtime_errors_and_keeps_its_cursors(self):
        replies = [{"data": {"cursors": {"claude-code-k": {"events": 2}}, "items": []}},
                   {"error": "boom", "code": "bad_request"},
                   {"data": {"cursors": {}, "items": []}}]

        _, err, sent = self.run_watch(replies, ticks=3)

        self.assertIn("Runtime error: boom", err)
        self.assertEqual(sent[2]["cursors"], {"claude-code-k": {"events": 2}})

    def test_shows_a_repeated_runtime_error_once(self):
        failing = {"error": "boom", "code": "runtime_error"}

        _, err, sent = self.run_watch([failing, failing, failing], ticks=3)

        self.assertEqual((err.count("Runtime error: boom"), len(sent)), (1, 3))

    def test_stops_on_an_outdated_runtime_so_it_can_idle_out(self):
        outdated = {"error": "unknown op 'view'"}

        _, err, sent = self.run_watch([outdated, outdated], ticks=2, exit_code=1)

        self.assertEqual(len(sent), 1)
        self.assertIn("mitl stop", err)


class ClientReplyTest(IsolatedHome):
    def reply_with(self, *chunks: bytes) -> Dict[str, Any]:
        class CutSocket:
            def __init__(self, *_: Any) -> None:
                self.left = list(chunks)

            def __enter__(self) -> CutSocket:
                return self

            def __exit__(self, *_: Any) -> None:
                return None

            def settimeout(self, _: float) -> None:
                return None

            def connect(self, _: str) -> None:
                return None

            def sendall(self, _: bytes) -> None:
                return None

            def recv(self, _: int) -> bytes:
                return self.left.pop(0) if self.left else b""

        with mock.patch.object(client.socket, "socket", CutSocket):
            return client.request({"op": "ping"}, timeout_s=1.0)

    def test_a_reply_cut_off_mid_write_means_the_runtime_is_unavailable(self):
        with self.assertRaises(client.RuntimeUnavailable):
            self.reply_with(b'{"data": {"cursors": {"claude-code-k"')

    def test_a_reply_in_several_chunks_is_read_whole(self):
        self.assertEqual(self.reply_with(b'{"data": ', b'{"ok": true}}\n'), {"data": {"ok": True}})


class CliTest(IsolatedHome):
    def test_ui_and_watch_commands_start_their_views(self):
        for command, module in (("ui", ui), ("watch", watch)):
            with self.subTest(command=command), mock.patch.object(module, "start", return_value=0) as started:
                self.assertEqual(cli.main([command]), 0)
                started.assert_called_once_with()
