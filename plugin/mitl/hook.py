"""Claude Code adapter: one hook script for every lifecycle event. Standard library only; it never blocks work.

Hook input and output fields: https://code.claude.com/docs/en/hooks.md
"""
from __future__ import annotations

import json
import logging
import os
import sys
import uuid
from dataclasses import replace
from datetime import datetime, timezone
from typing import Any, Dict, List, Mapping, Optional, TextIO

from . import client, commands_local, config, paths, session, spool
from .agents.runner import INTERNAL_ENV
from .domain import LEVELS
from .redact import redact

HOST = "claude-code"
FILE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
CONTENT_LIMIT = 4000


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _clip(value: Any, limit: int = CONTENT_LIMIT) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, default=str)
    return text if len(text) <= limit else text[:limit] + f" [... {len(text) - limit} more chars]"


def _event(actor: str, kind: str, content: str, meta: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    return {"id": f"ev_{uuid.uuid4().hex[:12]}", "ts": _now(), "actor": actor, "kind": kind,
            "content": redact(content), "meta": dict(meta or {})}


def to_events(event_name: str, payload: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """Normalize one hook payload into events. Assistant replies come from `last_assistant_message` at Stop."""
    if event_name == "UserPromptSubmit":
        return [_event("person", "message", str(payload.get("prompt", "")))]
    if event_name == "PostToolUse":
        tool = str(payload.get("tool_name", "tool"))
        tool_input = payload.get("tool_input", {}) or {}
        if tool in FILE_TOOLS:
            path = tool_input.get("file_path") or tool_input.get("notebook_path") or "?"
            change = {k: tool_input[k] for k in ("old_string", "new_string", "content", "edits", "new_source") if k in tool_input}
            return [_event("ai", "file_change", f"{tool} {path}\n{_clip(change)}", {"tool": tool, "path": path, "author": "ai"})]
        return [_event("tool", "tool_result", f"{tool} {_clip(tool_input, 1500)}\n-> {_clip(payload.get('tool_response', ''))}",
                       {"tool": tool})]
    if event_name in ("Stop", "SubagentStop"):
        message = payload.get("last_assistant_message")
        if not message:
            return []
        actor = "ai" if event_name == "Stop" else "subagent"
        return [_event(actor, "message", _clip(message if isinstance(message, str) else json.dumps(message), 12000))]
    if event_name == "SessionStart":
        return [_event("tool", "marker", f"session {payload.get('source', 'start')}")]
    return []


def _auto_level(cwd: Optional[str]) -> Optional[str]:
    wanted = os.environ.get("MITL") or config.resolve(cwd).get("auto_on")
    if not wanted or str(wanted).lower() in ("0", "off", "false"):
        return None
    return str(wanted).lower()


def _context(event_name: str, text: str) -> Dict[str, Any]:
    return {"hookSpecificOutput": {"hookEventName": event_name, "additionalContext": text}}


def handle(event_name: str, payload: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    key = paths.session_key(HOST, str(payload.get("session_id", "unknown")))
    state = session.load(key)
    if state.cwd is None and payload.get("cwd"):
        state = replace(state, cwd=str(payload["cwd"]))

    argv = commands_local.parse(str(payload.get("prompt", ""))) if event_name == "UserPromptSubmit" else None
    if argv is not None:
        return {"decision": "block", "reason": _command(state, argv),
                "hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "suppressOriginalPrompt": True}}

    if not state.on and state.updated == 0.0:
        level = _auto_level(state.cwd)
        if level is not None:
            state = session.save(replace(state, on=True, level=level if level in LEVELS else None, preamble_due=True))
    if not state.on:
        return None

    settings = config.resolve(state.cwd)
    if event_name in ("PreCompact",) or (event_name == "SessionStart" and payload.get("source") in ("compact", "clear")):
        state = session.save(replace(state, preamble_due=True))
    spool.append(key, to_events(event_name, payload))
    if event_name == "SessionStart":
        client.warm()

    if event_name == "UserPromptSubmit":
        budget = int(settings["budgets_ms"]["prompt"])
        reply = client.call({"op": "steer", "session": key, "point": "prompt", "prompt": payload.get("prompt"),
                             "budget_ms": budget}, timeout_s=budget / 1000 + 1.5, start_wait_s=budget / 1000)
        output: Dict[str, Any] = _context(event_name, reply["context"]) if reply.get("context") else {}
        if reply.get("notices"):
            output["systemMessage"] = "\n".join(reply["notices"])
        return output or None
    if event_name == "PostToolUse":
        budget = int(settings["budgets_ms"]["tool"])
        reply = client.call({"op": "steer", "session": key, "point": "tool", "budget_ms": budget},
                            timeout_s=budget / 1000 + 0.5, start_wait_s=0.5)
        return _context(event_name, reply["context"]) if reply.get("context") else None
    trigger = {"Stop": "stop", "SessionEnd": "session_end"}.get(event_name)
    if trigger is not None:
        client.call({"op": "ingest", "session": key, "trigger": trigger}, timeout_s=2.0, start_wait_s=1.0)
    return None


def _command(state: session.SessionState, argv: List[str]) -> str:
    if argv[0] in commands_local.LOCAL:
        _, text = commands_local.run_local(state, argv)
        return text
    if not state.on and argv[0] == "status":
        return "Mind in the Loop is off for this session. /mitl on switches it on."
    try:
        reply = client.call({"op": "command", "session": state.key, "argv": argv}, timeout_s=10.0, start_wait_s=5.0)
    except client.RuntimeUnavailable:
        return ("The Mind in the Loop runtime is starting (the first start installs DuckDB, which can take a minute). "
                "Try again shortly; `mitl setup` in a shell shows progress.")
    return str(reply.get("text") or reply.get("error") or "")


def main(event_name: str, stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> int:
    if os.environ.get(INTERNAL_ENV):
        return 0
    try:
        payload = json.load(stdin)
        output = handle(event_name, payload)
        if output:
            stdout.write(json.dumps(output))
    except Exception:
        try:
            paths.ensure_private_dir(paths.logs_dir())
            logging.basicConfig(filename=str(paths.logs_dir() / "hook.log"), level=logging.WARNING)
            logging.getLogger("mitl.hook").exception("hook %s failed", event_name)
        except Exception:
            pass
    return 0
