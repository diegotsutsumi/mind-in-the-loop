#!/usr/bin/env python3
"""Manual smoke test against the real `claude` CLI: drives the hook through the rubber-stamp review from the
software engineering domain test and prints what each agent produced. Costs a few model calls.

Usage: python3 scripts/smoke_real.py [--keep]
Runs in a throwaway MITL_HOME (installs DuckDB there on first start), so your real record is untouched.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "bin" / "mitl"


def main() -> int:
    home = tempfile.mkdtemp(prefix="mitl-smoke-")
    env = {**{k: v for k, v in os.environ.items() if k not in ("MITL", "MITL_INTERNAL", "MITL_CLAUDE_BIN")}, "MITL_HOME": home}
    session_id = "smoke"

    def run(*args: str, stdin: str = "", timeout: int = 600) -> subprocess.CompletedProcess:
        return subprocess.run(["python3", "-I", str(LAUNCHER), *args], input=stdin, env=env, capture_output=True,
                              text=True, timeout=timeout)

    def hook(event: str, **payload) -> dict:
        result = run("hook", "claude-code", event, stdin=json.dumps({"session_id": session_id, "cwd": home, **payload}))
        return json.loads(result.stdout) if result.stdout.strip() else {}

    def say(title: str, body: str) -> None:
        print(f"\n=== {title} ===\n{body}")

    try:
        started = time.monotonic()
        setup = run("setup")
        say("setup", (setup.stdout + setup.stderr).strip() + f" ({time.monotonic() - started:.0f}s)")
        say("/mitl on standard", hook("UserPromptSubmit", prompt="/mitl on standard").get("reason", ""))

        first = hook("UserPromptSubmit", prompt="Summarise this PR for me.")
        say("context injected at first prompt", json.dumps(first, indent=1)[:600])
        hook("PostToolUse", tool_name="Bash", tool_input={"command": "gh pr diff 42"},
             tool_response="+ for attempt in range(3):\n+     try:\n+         return provider.charge(order.amount)\n"
                           "+     except Timeout:\n+         sleep(2 ** attempt)")
        hook("Stop", last_assistant_message="It adds retry with exponential backoff (3 attempts) around the payment "
                                            "provider's charge call, plus unit tests that mock the HTTP client. All tests pass.")

        def wait(label: str) -> None:
            deadline = time.monotonic() + 420
            status = ""
            while time.monotonic() < deadline:
                status = hook("UserPromptSubmit", prompt="/mitl status").get("reason", "")
                if any(word in status for word in ("pending", "error", "no cognitively demanding work")):
                    break
                time.sleep(3)
            say(f"status after {label} ({time.monotonic() - started:.0f}s)", status)

        wait("turn 1")
        steered = hook("UserPromptSubmit", prompt="ok looks fine. Draft an approval comment.")
        say("context injected at turn 2", steered.get("hookSpecificOutput", {}).get("additionalContext", "(none)"))
        hook("Stop", last_assistant_message='Draft: "LGTM. Clean retry logic, good test coverage."')
        wait("turn 2")
        steered = hook("UserPromptSubmit", prompt="ship it")
        say("context injected at turn 3", steered.get("hookSpecificOutput", {}).get("additionalContext", "(none)"))
        say("/mitl why", hook("UserPromptSubmit", prompt="/mitl why").get("reason", ""))
        say("/mitl trace", hook("UserPromptSubmit", prompt="/mitl trace").get("reason", "")[:4000])
        return 0
    finally:
        run("stop", timeout=60)
        if "--keep" in sys.argv:
            print(f"\nKept MITL_HOME at {home}")
        else:
            time.sleep(1)
            shutil.rmtree(home, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
