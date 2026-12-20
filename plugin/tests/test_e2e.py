"""End to end: the real hook script and a real runtime process, with a fake `claude` binary for the model."""
from __future__ import annotations

import fcntl
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from typing import Any, Dict, Optional

from tests.script import MOVE

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "bin" / "mitl"
FAKE = ROOT / "tests" / "fixtures" / "fake_claude.py"


class EndToEndTest(unittest.TestCase):
    def setUp(self) -> None:
        self.home = tempfile.mkdtemp(prefix="mitl-e2e-")
        self.env = {
            **{k: v for k, v in os.environ.items() if k not in ("MITL", "MITL_INTERNAL")},
            "MITL_HOME": self.home,
            "MITL_CLAUDE_BIN": str(FAKE),
            "MITL_FAKE_LOG": str(Path(self.home) / "agents.log"),
        }
        (Path(self.home) / "config.json").write_text(json.dumps({"fast_path": False}))

    def tearDown(self) -> None:
        self.mitl("stop")
        pid_file = Path(self.home) / "run" / "mitl.pid"
        deadline = time.monotonic() + 15
        while pid_file.exists() and time.monotonic() < deadline:
            pid = pid_file.read_text().strip()
            if not pid or not self._alive(int(pid)):
                break
            time.sleep(0.1)
        if pid_file.exists() and pid_file.read_text().strip():
            self.assertFalse(self._alive(int(pid_file.read_text())), "runtime still running after stop")
        shutil.rmtree(self.home, ignore_errors=True)

    @staticmethod
    def _alive(pid: int) -> bool:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        return True

    def mitl(self, *args: str, stdin: str = "") -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(LAUNCHER), *args], input=stdin, env=self.env,
                              capture_output=True, text=True, timeout=60)

    def hook(self, event: str, **payload: Any) -> Dict[str, Any]:
        result = self.mitl("hook", "claude-code", event, stdin=json.dumps({"session_id": "e2e", "cwd": self.home, **payload}))
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout) if result.stdout.strip() else {}

    def wait_for(self, text: str, command: str = "/mitl status", timeout_s: float = 30) -> str:
        deadline = time.monotonic() + timeout_s
        reason = ""
        while time.monotonic() < deadline:
            reason = self.hook("UserPromptSubmit", prompt=command).get("reason", "")
            if text in reason:
                return reason
            time.sleep(0.3)
        self.fail(f"'{text}' never appeared; last output:\n{reason}")

    def context(self, output: Dict[str, Any]) -> Optional[str]:
        return output.get("hookSpecificOutput", {}).get("additionalContext")

    def test_a_burst_of_session_starts_starts_one_runtime(self):
        payload = json.dumps({"session_id": "burst", "cwd": self.home, "source": "startup"})
        hooks = [subprocess.Popen([sys.executable, "-I", str(LAUNCHER), "hook", "claude-code", "SessionStart"],
                                  stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, env={**self.env, "MITL": "standard"})
                 for _ in range(6)]
        threads = [threading.Thread(target=hook.communicate, args=(payload.encode(), 30)) for hook in hooks]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        log = Path(self.home) / "logs" / "runtime.log"
        deadline = time.monotonic() + 30
        while "listening" not in (log.read_text() if log.exists() else "") and time.monotonic() < deadline:
            time.sleep(0.1)
        time.sleep(1.0)
        self.assertEqual(log.read_text().count("listening on"), 1)
        self.assertNotIn("another runtime holds", log.read_text())
        with open(Path(self.home) / "run" / "start.lock", "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_session_from_switch_on_to_steered_prompt_to_switch_off(self):
        self.assertEqual(self.hook("UserPromptSubmit", prompt="Summarise this PR"), {}, "off means off")

        switched = self.hook("UserPromptSubmit", prompt="/mitl on standard")
        self.assertEqual(switched["decision"], "block")
        self.assertIn("on (standard)", switched["reason"])

        first = self.hook("UserPromptSubmit", prompt="Summarise this PR for me.")
        self.assertIn("Mind in the Loop is on", self.context(first) or "")
        self.hook("PostToolUse", tool_name="Read", tool_input={"file_path": "src/payments/client.ts"}, tool_response="...")
        self.hook("Stop", last_assistant_message="It adds retry with exponential backoff to the payment client.")

        status = self.wait_for("pending development move")
        self.assertIn("code-review", status)

        steered = self.hook("UserPromptSubmit", prompt="ok looks fine. Draft an approval comment.")
        self.assertIn(MOVE, self.context(steered) or "")
        self.assertNotIn("Mind in the Loop is on", self.context(steered) or "")
        why = self.hook("UserPromptSubmit", prompt="/mitl why")["reason"]
        self.assertIn("situation ai_doing_everything", why)

        agents = Path(self.env["MITL_FAKE_LOG"]).read_text().split()
        self.assertEqual(agents[:3], ["tracer", "evaluator", "recommender"])

        self.assertIn("is off", self.hook("UserPromptSubmit", prompt="/mitl off")["reason"])
        self.assertEqual(self.hook("UserPromptSubmit", prompt="Next PR please"), {})
        self.assertIn("off", self.hook("UserPromptSubmit", prompt="/mitl status")["reason"])

    def test_shell_cli_reaches_the_same_session(self):
        self.hook("UserPromptSubmit", prompt="/mitl on")
        status = self.mitl("status")
        self.assertEqual(status.returncode, 0, status.stderr)
        self.assertIn("level auto (template)", status.stdout)
        self.assertIn("ok", self.mitl("template", "validate").stdout)
        line = self.mitl("statusline", stdin=json.dumps({"session_id": "e2e"}))
        self.assertIn("MITL ·", line.stdout)


if __name__ == "__main__":
    unittest.main()
