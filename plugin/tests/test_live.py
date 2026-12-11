"""Live: real Claude Code sessions with this plugin loaded, real hook payloads and real agent model calls.

Opt in with MITL_LIVE=1; each run costs a few model calls and takes a few minutes. Every test uses a throwaway
MITL_HOME and working folder, and deletes the session transcripts it creates.
"""
from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
import uuid
from pathlib import Path
from typing import Any, Dict, List

from mitl.agents import host_settings
from mitl.store import SessionStore

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "bin" / "mitl"
CLAUDE = shutil.which("claude")
LIVE = os.environ.get("MITL_LIVE") == "1" and CLAUDE is not None
PREAMBLE = "Mind in the Loop is on for this session."
TEST_BUDGET_S = 480
CLEANUP_BUDGET_S = 30

CHANGE = """\
def charge(order):
    for attempt in range(3):
        try:
            return provider.charge(order.amount)
        except Timeout:
            sleep(2 ** attempt)
"""


@unittest.skipUnless(LIVE, "set MITL_LIVE=1 with the claude CLI on PATH to run live sessions; costs model calls")
class LiveSessionTest(unittest.TestCase):
    def setUp(self) -> None:
        self.deadline = time.monotonic() + TEST_BUDGET_S
        self.home = Path(tempfile.mkdtemp(prefix="mitl-live-"))
        self.work = Path(tempfile.mkdtemp(prefix="mitl-live-work-")).resolve()
        (self.work / "payments.py").write_text(CHANGE)
        self.session_id = str(uuid.uuid4())
        self.key = f"claude-code-{self.session_id}"
        self.auth = host_settings.write_auth_settings(host_settings.user_settings_path(), self.home / "live-auth.json")
        self.env = {
            **{k: v for k, v in os.environ.items() if not k.startswith("MITL")},
            "MITL_HOME": str(self.home),
        }

    def tearDown(self) -> None:
        self.mitl("stop")
        pid_file = self.home / "run" / "mitl.pid"
        alive = not self._stopped(pid_file, CLEANUP_BUDGET_S)
        if alive:
            os.kill(int(pid_file.read_text()), signal.SIGTERM)
        for project in {transcript.parent for transcript in self.transcripts()}:
            shutil.rmtree(project)
        shutil.rmtree(self.home, ignore_errors=True)
        shutil.rmtree(self.work, ignore_errors=True)
        self.assertFalse(alive, "runtime still running after stop")

    def remaining(self) -> float:
        left = self.deadline - time.monotonic()
        if left <= 0:
            self.fail(f"live test exceeded its {TEST_BUDGET_S}s budget")
        return left

    def _stopped(self, pid_file: Path, within_s: float) -> bool:
        deadline = time.monotonic() + within_s
        while pid_file.exists() and self._alive(pid_file) and time.monotonic() < deadline:
            time.sleep(0.5)
        return not (pid_file.exists() and self._alive(pid_file))

    @staticmethod
    def _alive(pid_file: Path) -> bool:
        pid = pid_file.read_text().strip()
        if not pid:
            return False
        try:
            os.kill(int(pid), 0)
        except ProcessLookupError:
            return False
        return True

    def install_runtime(self) -> None:
        setup = self.mitl("setup")
        self.assertEqual(setup.returncode, 0, setup.stderr)

    def mitl(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(LAUNCHER), *args], env=self.env, capture_output=True,
                              text=True, timeout=120)

    def command(self, *args: str) -> str:
        result = self.mitl("--session", self.key, *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def turn(self, prompt: str, mitl: str = "", agents: str = "") -> Dict[str, Any]:
        resume = any(self.transcripts())
        argv = [str(CLAUDE), "-p", prompt, "--output-format", "json", "--model", "haiku",
                "--plugin-dir", str(ROOT), "--setting-sources", "", "--settings", str(self.auth),
                "--allowedTools", "Read", *(["--resume"] if resume else ["--session-id"]), self.session_id]
        env = {**self.env, **({"MITL": mitl} if mitl else {}), **({"MITL_CLAUDE_BIN": agents} if agents else {})}
        result = subprocess.run(argv, cwd=self.work, env=env, capture_output=True, text=True, timeout=self.remaining())
        self.assertEqual(result.returncode, 0, result.stderr[-2000:])
        reply = json.loads(result.stdout)
        self.assertFalse(reply.get("is_error"), reply)
        self.assertEqual(reply["session_id"], self.session_id)
        return reply

    def transcripts(self) -> List[Path]:
        projects = host_settings.user_settings_path().parent / "projects"
        return sorted(projects.glob(f"*/{self.session_id}.jsonl"))

    def injected(self, text: str) -> int:
        records = (json.loads(line) for path in self.transcripts() for line in path.read_text().splitlines() if line)
        return sum(1 for record in records if record.get("attachment", {}).get("type") == "hook_additional_context"
                   and text in json.dumps(record["attachment"].get("content")))

    def pending_moves(self) -> List[str]:
        return [line.split()[3] for line in self.command("status").splitlines() if line.strip().startswith("pending ")]

    def wait_for_decision(self) -> None:
        while True:
            status = self.command("status")
            self.assertNotIn("error:", status)
            if "decision by recommender" in self.command("trace"):
                return
            time.sleep(min(5.0, self.remaining()))

    def stop_runtime(self) -> None:
        self.mitl("stop")
        self.assertTrue(self._stopped(self.home / "run" / "mitl.pid", self.remaining()), "runtime still running after stop")

    def stored(self) -> SessionStore:
        store = SessionStore(self.key, self.home / "sessions" / self.key / "events.duckdb")
        self.addCleanup(store.close)
        return store

    def test_reviewer_rubber_stamping_an_ai_summary_is_captured_read_and_steered(self):
        self.install_runtime()
        self.turn("Read payments.py and tell me what this change does. I have to review it.", mitl="standard")
        self.assertEqual(self.injected(PREAMBLE), 1, "the preamble reaches the model at the first prompt")
        self.wait_for_decision()
        pending = self.pending_moves()

        self.turn("ok looks fine. Draft an approval comment so I can ship it.", mitl="standard")
        if pending:
            self.assertGreaterEqual(self.injected("<mitl-move>"), 1, "a pending move is delivered at the next prompt")
            self.assertIn("delivered", self.command("why", pending[0]))
        self.stop_runtime()

        store = self.stored()
        events = [(e.actor, e.kind, e.content) for e in store.events()]
        self.assertEqual([c for a, k, c in events if (a, k) == ("person", "message")],
                         ["Read payments.py and tell me what this change does. I have to review it.",
                          "ok looks fine. Draft an approval comment so I can ship it."])
        self.assertEqual(len([c for a, k, c in events if (a, k) == ("ai", "message")]), 2)
        self.assertTrue(any(a == "tool" and c.startswith("Read ") for a, k, c in events))
        self.assertEqual(store.checkpoint("tracer"), store.last_seq(), "the tracer has read every captured event")
        annotations = {(a.type, a.by) for a in store.annotations()}
        self.assertNotIn("error", {kind for kind, _ in annotations})
        self.assertLessEqual({("attribution", "tracer"), ("cognition_reading", "evaluator"), ("decision", "recommender")},
                             annotations)

    def test_resuming_a_session_does_not_repeat_the_preamble(self):
        self.turn("Say hi.", mitl="standard", agents="/usr/bin/false")
        self.turn("Say bye.", mitl="standard", agents="/usr/bin/false")
        self.assertEqual(self.injected(PREAMBLE), 1)

    def test_first_prompt_gets_the_preamble_while_the_runtime_cold_starts(self):
        self.turn("Say hi.", mitl="standard", agents="/usr/bin/false")
        self.assertEqual(self.injected(PREAMBLE), 1)

    def test_off_means_off_in_a_live_session(self):
        self.turn("Read payments.py and tell me what this change does.")
        self.assertEqual(self.injected(PREAMBLE), 0)
        self.assertIn("off", self.command("status"))
        self.assertFalse((self.home / "sessions" / self.key / "spool.jsonl").exists(), "nothing is captured")
        self.assertFalse((self.home / "sessions" / self.key / "events.duckdb").exists(), "nothing is stored")


if __name__ == "__main__":
    unittest.main()
