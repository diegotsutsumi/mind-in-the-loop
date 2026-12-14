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
table{border-collapse:collapse;width:100%;margin:12px 0;table-layout:fixed}
th,td{border:1px solid #ddd;padding:6px;text-align:left;font-size:13px;word-wrap:break-word;overflow-wrap:anywhere}
th{background:#f3f3f3}
.card{border:1px solid #ddd;border-radius:8px;padding:12px;margin:12px 0;background:#fff}
.badge{display:inline-block;padding:2px 6px;border-radius:4px;background:#eef;font-size:11px;margin-right:6px}
.table-wrap{overflow-x:auto}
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
  let html='<p><b>Traces:</b> '+data.traces.length+'</p>';
  data.traces.forEach(t=>{
    html+=`<div class="card"><h3>${t.id} <span class="badge">${t.state}</span> <span class="badge">${t.kind_of_work||'—'}</span> <span class="badge">${t.phase||'—'}</span></h3>`;
    if(t.moves && t.moves.length){
      html+='<h4>Suggested moves</h4><div class="table-wrap"><table><tr><th>ID</th><th>Kind</th><th>Practice</th><th>Status</th><th>Text</th></tr>';
      t.moves.forEach(m=>{
        html+=`<tr><td>${m.id}</td><td>${m.kind}</td><td>${m.practice}</td><td>${m.status}</td><td>${escapeHtml(m.text)}</td></tr>`;
      });
      html+='</table></div>';
    }else{
      html+='<i>No moves yet</i><br>';
    }
    if(t.annotations && t.annotations.length){
      html+='<h4>Reasoning annotations</h4>';
      t.annotations.forEach(a=>{
        html+='<div style="margin:8px 0"><b>'+a.type+'</b> by '+escapeHtml(a.by)+'<div class="table-wrap"><table><tr><th>Key</th><th>Value</th></tr>';
        const body = a.body && typeof a.body==='object' ? a.body : {value: a.body};
        Object.entries(body).forEach(([k,v])=>{
          const val = typeof v==='object'? JSON.stringify(v): String(v);
          html+=`<tr><td>${escapeHtml(k)}</td><td>${escapeHtml(val)}</td></tr>`;
        });
        html+='</table></div></div>';
      });
    }
    html+='</div>';
  });
  document.getElementById('content').innerHTML=html;
}
function escapeHtml(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')}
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
        # fetch moves per trace
        result = []
        for t in traces:
            rows = store._db.rows("SELECT id, kind, practice, text, status, created_ts FROM moves WHERE trace_id = ? ORDER BY created_ts DESC", (t.id,))
            moves = [{"id": r["id"], "kind": r["kind"], "practice": r["practice"], "text": r["text"], "status": r["status"], "created_ts": r["created_ts"]} for r in rows]
            # annotations for reasoning
            anns = store.annotations(t.id, types=["decision", "cognition_reading", "outcome_reading"])
            result.append({"id": t.id, "state": t.state, "kind_of_work": t.kind_of_work, "phase": t.phase, "moves": moves, "annotations": [{"type": a.type, "by": a.by, "body": a.body} for a in anns]})
        store.close()
        return result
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
