"""Local web UI for MITL traces, readings and record."""
from __future__ import annotations

import json
import socketserver
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

from . import paths
from .store import SessionStore


HTML_PAGE = """<!doctype html>
<html>
<head>
<meta charset="utf-8"/>
<title>MITL UI</title>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<style>
body{font-family:system-ui,Segoe UI,Roboto,Helvetica,Arial,sans-serif;margin:0;padding:0;background:#fafafa;color:#111}
header{background:#111;color:#fff;padding:12px 20px;font-weight:600}
main{padding:20px;display:grid;grid-template-columns:280px 1fr;gap:20px}
aside{background:#fff;border:1px solid #ddd;border-radius:8px;padding:12px}
section{background:#fff;border:1px solid #ddd;border-radius:8px;padding:16px}
h2{margin-top:0;font-size:18px}
ul{list-style:none;padding:0;margin:0}
li{padding:6px 0;border-bottom:1px solid #eee}
li a{color:#0366d6;text-decoration:none}
pre{background:#f6f8fa;padding:10px;border-radius:6px;overflow:auto}
table{border-collapse:collapse;width:100%}
th,td{border:1px solid #ddd;padding:6px;text-align:left;font-size:13px}
th{background:#f3f3f3}
</style>
</head>
<body>
<header>Mind in the Loop — Local UI</header>
<main>
<aside>
<h2>Sessions</h2>
<ul id="sessions"><li>Loading…</li></ul>
</aside>
<section>
<h2 id="title">Welcome</h2>
<div id="content">Select a session on the left.</div>
</section>
</main>
<script>
async function loadSessions(){
  const res = await fetch('/api/sessions');
  const data = await res.json();
  const ul = document.getElementById('sessions');
  ul.innerHTML='';
  data.sessions.forEach(s=>{
    const li=document.createElement('li');
    const a=document.createElement('a');
    a.href='#';
    a.textContent=s.key+' — '+s.traces+' traces';
    a.onclick=(e)=>{e.preventDefault(); loadSession(s.key);};
    li.appendChild(a);
    ul.appendChild(li);
  });
}
async function loadSession(key){
  document.getElementById('title').textContent='Session '+key;
  const res=await fetch('/api/session/'+encodeURIComponent(key)+'/traces');
  const data=await res.json();
  let html='<p><b>Traces:</b> '+data.traces.length+'</p><table><tr><th>ID</th><th>State</th><th>Kind</th><th>Phase</th></tr>';
  data.traces.forEach(t=>{
    html+=`<tr><td>${t.id}</td><td>${t.state}</td><td>${t.kind_of_work||''}</td><td>${t.phase||''}</td></tr>`;
  });
  html+='</table>';
  document.getElementById('content').innerHTML=html;
}
loadSessions();
</script>
</body>
</html>"""


def _list_sessions() -> list[dict[str, Any]]:
    sessions_dir = paths.sessions_dir()
    out = []
    if sessions_dir.exists():
        for d in sessions_dir.iterdir():
            if not d.is_dir():
                continue
            key = d.name
            try:
                store = SessionStore(key)
                traces = store.traces()
                store.close()
                out.append({"key": key, "traces": len(traces)})
            except Exception:
                out.append({"key": key, "traces": 0})
    return out


def _session_traces(key: str) -> list[dict[str, Any]]:
    try:
        store = SessionStore(key)
        traces = store.traces()
        store.close()
        return [{"id": t.id, "state": t.state, "kind_of_work": t.kind_of_work, "phase": t.phase} for t in traces]
    except Exception:
        return []


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def do_GET(self):
        if self.path == "/":
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode())
            return
        if self.path.startswith("/api/sessions"):
            data = {"sessions": _list_sessions()}
            self._json(data)
            return
        if self.path.startswith("/api/session/"):
            parts = self.path.split("/")
            # /api/session/<key>/traces
            if len(parts) >= 5 and parts[4] == "traces":
                key = parts[3]
                data = {"traces": _session_traces(key)}
                self._json(data)
                return
        self.send_response(HTTPStatus.NOT_FOUND)
        self.end_headers()

    def _json(self, obj: Any):
        body = json.dumps(obj).encode()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def start():
    # Find free port
    port = 8765
    for p in range(8765, 8800):
        try:
            server = HTTPServer(("127.0.0.1", p), Handler)
            break
        except OSError:
            continue
    else:
        print("Failed to bind UI server")
        return 1
    print(f"MITL UI running at http://127.0.0.1:{p}/")
    threading.Thread(target=webbrowser.open, args=(f"http://127.0.0.1:{p}/",), daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0
