"""`mitl ui`: a local web page with each session's traces, moves, reasoning and the record. Standard library only.

Every read goes through the runtime, which owns the stores; this process never opens a database file.
"""
from __future__ import annotations

import contextlib
import json
import logging
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer, ThreadingHTTPServer
from typing import Any, Dict, Optional, Tuple
from urllib.parse import unquote, urlsplit

from . import client, paths

log = logging.getLogger("mitl.ui")

PORTS = range(8765, 8800)
LOCAL_HOSTS = ("127.0.0.1", "localhost")
SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                               "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}

HTML_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mind in the Loop</title>
<style>
body{font-family:system-ui,-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;margin:0;background:#fafafa;color:#111}
header{background:#111;color:#fff;padding:12px 20px;font-weight:600}
main{padding:20px;display:grid;grid-template-columns:280px 1fr;gap:20px}
aside,section{background:#fff;border:1px solid #ddd;border-radius:8px;padding:16px;min-width:0}
h2{margin-top:0;font-size:18px}
h3{font-size:15px;margin:0 0 8px}
h4{font-size:13px;margin:12px 0 4px;color:#444}
ul{list-style:none;padding:0;margin:0}
li{padding:6px 0;border-bottom:1px solid #eee}
button.link{background:none;border:0;padding:0;color:#0366d6;cursor:pointer;font:inherit;text-align:left;word-break:break-all}
.muted{color:#666;font-size:12px}
.error{background:#fdecea;color:#8a1c12;border:1px solid #f5c2bd;border-radius:6px;padding:8px 12px;margin:8px 0}
table{border-collapse:collapse;width:100%;margin:8px 0;table-layout:fixed}
th,td{border:1px solid #ddd;padding:6px;text-align:left;font-size:13px;overflow-wrap:anywhere;vertical-align:top}
th{background:#f3f3f3}
.card{border:1px solid #ddd;border-radius:8px;padding:12px;margin:12px 0}
.badge{display:inline-block;padding:2px 6px;border-radius:4px;background:#eef;font-size:11px;margin-left:6px;font-weight:400}
.table-wrap{overflow-x:auto}
</style>
</head>
<body>
<header>Mind in the Loop</header>
<main>
<aside><h2>Sessions</h2><div id="sessions">Loading…</div></aside>
<section><h2 id="title">Select a session</h2><div id="content"></div></section>
</main>
<script>
"use strict";
function el(tag, props, ...children) {
  const node = document.createElement(tag);
  Object.assign(node, props || {});
  for (const child of children.flat()) {
    if (child !== null && child !== undefined) node.append(child instanceof Node ? child : String(child));
  }
  return node;
}
function text(value) {
  if (value === null || value === undefined) return "";
  return typeof value === "object" ? JSON.stringify(value) : String(value);
}
function table(headers, rows) {
  return el("div", {className: "table-wrap"}, el("table", null,
    el("tr", null, headers.map(h => el("th", null, h))),
    rows.map(r => el("tr", null, r.map(c => el("td", null, text(c)))))));
}
async function api(path) {
  const res = await fetch(path);
  const body = await res.json().catch(() => ({error: "Unreadable answer (HTTP " + res.status + ")."}));
  if (!res.ok) throw new Error(body.error || "HTTP " + res.status);
  return body;
}
async function loadSessions() {
  const target = document.getElementById("sessions");
  try {
    const data = await api("/api/sessions");
    if (!data.sessions.length) {
      target.replaceChildren(el("p", {className: "muted"}, "No sessions yet. Turn MITL on in a session with /mitl on."));
      return;
    }
    target.replaceChildren(el("ul", null, data.sessions.map(s => el("li", null,
      el("button", {className: "link", onclick: () => loadSession(s.key)}, s.key),
      el("div", {className: "muted"}, (s.on ? "on" : "off") + " · updated " + new Date(s.updated * 1000).toLocaleString())))));
  } catch (err) {
    target.replaceChildren(el("div", {className: "error"}, err.message));
  }
}
function traceCard(t) {
  const card = el("div", {className: "card"}, el("h3", null, text(t.id),
    el("span", {className: "badge"}, text(t.state)),
    el("span", {className: "badge"}, text(t.kind_of_work) || "—"),
    el("span", {className: "badge"}, text(t.phase) || "—")));
  if (t.moves.length) {
    card.append(el("h4", null, "Suggested moves"),
      table(["ID", "Kind", "Practice", "Status", "Text"], t.moves.map(m => [m.id, m.kind, m.practice, m.status, m.text])));
  } else {
    card.append(el("p", {className: "muted"}, "No moves yet"));
  }
  if (t.annotations.length) {
    card.append(el("h4", null, "Reasoning"));
    for (const a of t.annotations) {
      const body = a.body && typeof a.body === "object" ? a.body : {value: a.body};
      card.append(el("div", null, el("b", null, text(a.type)), " by " + text(a.by), table(["Key", "Value"], Object.entries(body))));
    }
  }
  return card;
}
function recordSection(r) {
  const section = el("div", null, el("h3", null, "Your record for " + text(r.template)),
    el("p", {className: "muted"}, "Private; never sent to the working agent."));
  section.append(r.cells.length
    ? table(["Cell", "Level", "Weight", "Readings", "Settled"],
            r.cells.map(c => [c.cell, c.level, c.weight, c.readings, c.settled ? "yes" : "no"]))
    : el("p", {className: "muted"}, "No closed traces yet."));
  if (r.uptake.length) section.append(el("p", null, "Open uptake checks: " + r.uptake.join(", ")));
  if (r.kinds.length) {
    section.append(table(["Kind of work", "Your role", "Closed traces", "Accepted without engagement"],
      r.kinds.map(k => [k.kind, k.role, k.traces, k.zombies])));
  }
  return section;
}
let selected = null;
async function loadSession(key) {
  selected = key;
  document.getElementById("title").textContent = "Session " + key;
  const content = document.getElementById("content");
  content.replaceChildren(el("p", {className: "muted"}, "Loading…"));
  const base = "/api/sessions/" + encodeURIComponent(key);
  const [traces, record] = await Promise.allSettled([api(base + "/traces"), api(base + "/record")]);
  if (selected !== key) return;
  content.replaceChildren();
  if (record.status === "fulfilled") content.append(recordSection(record.value.record));
  else content.append(el("div", {className: "error"}, "Record: " + record.reason.message));
  if (traces.status === "fulfilled") {
    content.append(el("h3", null, "Traces: " + traces.value.traces.length), ...traces.value.traces.map(traceCard));
  } else {
    content.append(el("div", {className: "error"}, "Traces: " + traces.reason.message));
  }
}
loadSessions();
</script>
</body>
</html>
"""


class ViewError(Exception):
    def __init__(self, status: HTTPStatus, message: str):
        super().__init__(message)
        self.status = status


def _view(name: str, **params: Any) -> Any:
    try:
        return client.view(name, **params)
    except client.RuntimeUnavailable as exc:
        log.warning("runtime unavailable: %s", exc)
        raise ViewError(HTTPStatus.SERVICE_UNAVAILABLE, f"MITL runtime unavailable: {exc}. Run `mitl setup`, then reload.") from exc
    except client.ViewFailed as exc:
        if exc.code == "unknown_session":
            raise ViewError(HTTPStatus.NOT_FOUND, str(exc)) from exc
        if exc.code == "outdated_runtime":
            log.warning("%s", exc)
            raise ViewError(HTTPStatus.SERVICE_UNAVAILABLE, str(exc)) from exc
        log.error("runtime could not answer view %s: %s", name, exc)
        raise ViewError(HTTPStatus.BAD_GATEWAY, f"The runtime could not answer: {exc}") from exc


def _route(path: str) -> Tuple[str, Dict[str, Any]]:
    parts = urlsplit(path).path.split("/")[1:]
    if parts == ["api", "sessions"]:
        return "sessions", {}
    if len(parts) == 4 and parts[:2] == ["api", "sessions"] and parts[3] in ("traces", "record"):
        key = unquote(parts[2])
        if not paths.is_session_key(key):
            raise ViewError(HTTPStatus.NOT_FOUND, f"No session {key!r}.")
        return parts[3], {"session": key}
    raise ViewError(HTTPStatus.NOT_FOUND, "Not found.")


class Handler(BaseHTTPRequestHandler):
    server: HTTPServer
    server_version = "mitl-ui"

    def log_message(self, fmt: str, *args: Any) -> None:
        log.debug("%s " + fmt, self.address_string(), *args)

    def _trusted_host(self) -> bool:
        port = self.server.server_port
        return self.headers.get("Host") in {f"{host}:{port}" for host in LOCAL_HOSTS}

    def do_GET(self) -> None:
        if not self._trusted_host():
            self._send(HTTPStatus.FORBIDDEN, "application/json", {"error": "Open the UI at the address `mitl ui` printed."})
            return
        if urlsplit(self.path).path == "/":
            self._send(HTTPStatus.OK, "text/html; charset=utf-8", HTML_PAGE)
            return
        try:
            name, params = _route(self.path)
            self._send(HTTPStatus.OK, "application/json", {name: _view(name, **params)})
        except ViewError as exc:
            self._send(exc.status, "application/json", {"error": str(exc)})

    def _send(self, status: HTTPStatus, content_type: str, body: Any) -> None:
        payload = (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        for name, value in SECURITY_HEADERS.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(payload)


def _bind() -> Optional[HTTPServer]:
    for port in PORTS:
        with contextlib.suppress(OSError):
            return ThreadingHTTPServer(("127.0.0.1", port), Handler)
    return None


def start(open_browser: bool = True) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    server = _bind()
    if server is None:
        print(f"No free port between {PORTS.start} and {PORTS.stop - 1}; stop another `mitl ui` and retry.")
        return 1
    url = f"http://127.0.0.1:{server.server_port}/"
    print(f"MITL UI running at {url} (Ctrl-C to stop)")
    if open_browser:
        threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
    with contextlib.suppress(KeyboardInterrupt):
        server.serve_forever()
    server.server_close()
    return 0
