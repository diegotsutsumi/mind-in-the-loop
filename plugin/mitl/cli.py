"""`mitl` entry point: hook adapter, runtime, setup and the shell version of the /mitl commands."""
from __future__ import annotations

import json
import sys
from typing import List, Optional, Tuple

from . import client, commands_local, paths, session

USAGE = """usage:
  mitl hook claude-code <HookEvent>     (called by the plugin's hooks)
  mitl serve                            run the runtime in the foreground
  mitl setup                            install the runtime's DuckDB virtualenv now
  mitl stop                             stop the runtime after its running work finishes
  mitl template validate [<id>]         check a template against the spec pack
  mitl statusline                       one-line indicator for a status line script
  mitl ui                               start local web UI for traces and record
  mitl watch                            live view of pipeline events
  mitl [--session <key>] <command> ...  any /mitl command, e.g. `mitl status`, `mitl off`
"""


def _session_arg(argv: List[str]) -> Tuple[Optional[str], List[str]]:
    if len(argv) >= 2 and argv[0] == "--session":
        return argv[1], argv[2:]
    return None, argv


def main(argv: List[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(USAGE)
        return 0
    if argv[0] == "hook":
        from . import hook

        return hook.main(argv[2] if len(argv) > 2 else "")
    if argv[0] == "serve":
        from . import bootstrap

        try:
            bootstrap.ensure_runtime(["serve"])
        except bootstrap.SetupFailed as exc:
            print(exc, file=sys.stderr)
            return 1
        from . import server

        return server.serve()
    if argv[0] == "setup":
        from . import bootstrap

        try:
            print(f"DuckDB runtime ready: {bootstrap.install(verbose=True, explicit=True)}")
        except bootstrap.SetupFailed as exc:
            print(exc, file=sys.stderr)
            return 1
        return 0
    if argv[0] == "stop":
        try:
            client.request({"op": "shutdown"}, timeout_s=5.0)
            print("Runtime stopping.")
        except client.RuntimeUnavailable:
            print("Runtime is not running.")
        return 0
    if argv[0] == "template" and argv[1:2] == ["validate"]:
        return _validate(argv[2] if len(argv) > 2 else None)
    if argv[0] == "statusline":
        return _statusline()
    if argv[0] == "ui":
        return _ui()
    if argv[0] == "watch":
        return _watch()

    key, rest = _session_arg(argv)
    state = session.load(key) if key else session.most_recent()
    if state is None:
        print("No Mind in the Loop session yet. Start one in Claude Code with /mitl on.")
        return 1
    rest = rest or ["status"]
    if rest[0] in commands_local.LOCAL:
        _, text = commands_local.run_local(state, rest)
    else:
        try:
            text = client.call({"op": "command", "session": state.key, "argv": rest}, timeout_s=30.0, start_wait_s=60.0)["text"]
        except client.RuntimeUnavailable as exc:
            print(f"Runtime unavailable: {exc}. Run `mitl setup`, then retry.", file=sys.stderr)
            return 1
    print(f"[{state.key}]\n{text}")
    return 0


def _validate(template_id: Optional[str]) -> int:
    from .jsonio import read_json
    from .spec import available_templates, find_template_dir, validate_template

    ids = [template_id] if template_id else available_templates()
    failed = False
    for tid in ids:
        directory = find_template_dir(tid)
        if directory is None:
            print(f"{tid}: not installed")
            failed = True
            continue
        problems = validate_template(read_json(directory / "template.json"), read_json(directory / "anchors.json", {}))
        print(f"{tid}: {'ok' if not problems else 'invalid'}")
        for problem in problems:
            print(f"  - {problem}")
        failed = failed or bool(problems)
    return 1 if failed else 0


def _statusline() -> int:
    state: Optional[session.SessionState]
    try:
        payload = json.load(sys.stdin)
        state = session.load(paths.session_key("claude-code", str(payload.get("session_id", ""))))
    except (ValueError, OSError):
        state = session.most_recent()
    if state is None or not state.on:
        print("MITL · off")
        return 0
    try:
        client.request({"op": "ping"}, timeout_s=0.3)
        health = "paused" if state.paused else (state.level or "auto")
    except client.RuntimeUnavailable:
        health = "down"
    print(f"MITL · {health}")
    return 0


def _ui() -> int:
    from . import ui

    return ui.start()


def _watch() -> int:
    from . import watch

    return watch.start()
