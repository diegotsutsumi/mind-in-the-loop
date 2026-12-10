from __future__ import annotations

import asyncio
import json
import os
import stat
import sys
from pathlib import Path
from typing import Any, Dict, Optional

from mitl.agents.runner import AgentCall, ClaudeCliCaller, Effort
from tests.helpers import IsolatedHome

RECORDER = """\
import json, os, sys
argv = sys.argv[1:]
path = argv[argv.index("--settings") + 1] if "--settings" in argv else None
with open(os.environ["RECORD_TO"], "w") as out:
    json.dump({"argv": argv, "settings_path": path,
               "settings": json.load(open(path)) if path else None,
               "settings_mode": os.stat(path).st_mode & 0o777 if path else None}, out)
print(json.dumps({"type": "result", "is_error": False, "structured_output": {"ok": True}}))
"""

BEDROCK_AUTH: Dict[str, Any] = {
    "awsCredentialExport": "aws configure export-credentials --profile work",
    "awsAuthRefresh": "aws sso login --profile work",
    "env": {"CLAUDE_CODE_USE_BEDROCK": "1", "AWS_REGION": "us-west-2", "AWS_SECRET_ACCESS_KEY": "s3cr3t-value"},
    "modelOverrides": {"claude-haiku-4-5": "arn:aws:bedrock:us-west-2:123456789012:application-inference-profile/abc"},
}
UNRELATED: Dict[str, Any] = {
    "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "mitl hook"}]}]},
    "enabledPlugins": {"mitl@mind-in-the-loop": True},
    "mcpServers": {"x": {"command": "x"}},
    "permissions": {"allow": ["Bash"]},
    "theme": "dark",
}


class ClaudeCliCallerTest(IsolatedHome):
    def setUp(self) -> None:
        super().setUp()
        self.dir = Path(os.environ["MITL_HOME"])
        self.fake = self.dir / "fake_claude"
        self.fake.write_text(f"#!{sys.executable}\n{RECORDER}")
        self.fake.chmod(0o700)
        self.record = self.dir / "record.json"
        self._saved_env = {k: os.environ.get(k) for k in ("RECORD_TO", "CLAUDE_CONFIG_DIR")}
        os.environ["RECORD_TO"] = str(self.record)
        self.config_dir = self.dir / "claude-config"
        self.config_dir.mkdir()
        os.environ["CLAUDE_CONFIG_DIR"] = str(self.config_dir)

    def tearDown(self) -> None:
        for key, value in self._saved_env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        super().tearDown()

    def write_user_settings(self, text: str) -> None:
        (self.config_dir / "settings.json").write_text(text)

    def call(self, effort: Optional[Effort] = None) -> Dict[str, Any]:
        call = AgentCall("tracer", "haiku", "system", "prompt", {"type": "object"}, 30, effort)
        output = asyncio.run(ClaudeCliCaller(str(self.fake))(call))
        self.assertEqual(output, {"ok": True})
        return json.loads(self.record.read_text())

    @staticmethod
    def flag(recorded: Dict[str, Any], name: str) -> Optional[str]:
        argv = recorded["argv"]
        return argv[argv.index(name) + 1] if name in argv else None

    def test_provider_auth_from_user_settings_reaches_the_agent_call(self):
        self.write_user_settings(json.dumps({**BEDROCK_AUTH, **UNRELATED}))
        recorded = self.call()
        self.assertEqual(recorded["settings"], BEDROCK_AUTH)

    def test_every_auth_key_is_forwarded(self):
        auth = {"apiKeyHelper": "~/bin/key.sh", "gcpAuthRefresh": "gcloud auth application-default login", **BEDROCK_AUTH}
        self.write_user_settings(json.dumps(auth))
        self.assertEqual(self.call()["settings"], auth)

    def test_agent_calls_stay_isolated_from_user_hooks_plugins_and_mcp(self):
        self.write_user_settings(json.dumps({**BEDROCK_AUTH, **UNRELATED}))
        recorded = self.call()
        self.assertEqual(self.flag(recorded, "--setting-sources"), "")
        self.assertEqual(self.flag(recorded, "--tools"), "")
        self.assertIn("--strict-mcp-config", recorded["argv"])
        self.assertTrue(set(UNRELATED).isdisjoint(recorded["settings"]))

    def test_effort_is_passed_only_when_set(self):
        self.assertEqual(self.flag(self.call("low"), "--effort"), "low")
        self.assertNotIn("--effort", self.call()["argv"])

    def test_credentials_never_appear_on_the_command_line_and_the_file_is_private(self):
        self.write_user_settings(json.dumps(BEDROCK_AUTH))
        recorded = self.call()
        self.assertNotIn("s3cr3t-value", " ".join(recorded["argv"]))
        self.assertEqual(recorded["settings_mode"], stat.S_IRUSR | stat.S_IWUSR)
        self.assertTrue(Path(recorded["settings_path"]).is_relative_to(self.dir))

    def test_without_user_settings_the_call_uses_the_default_login(self):
        self.assertEqual(self.call()["settings"], {})

    def test_unreadable_user_settings_are_reported_and_skipped(self):
        self.write_user_settings("{not json")
        with self.assertLogs("mitl.agents", level="WARNING") as logs:
            recorded = self.call()
        self.assertEqual(recorded["settings"], {})
        self.assertIn(str(self.config_dir / "settings.json"), logs.output[0])

    def test_user_settings_that_are_not_an_object_are_reported_and_skipped(self):
        self.write_user_settings("[1, 2]")
        with self.assertLogs("mitl.agents", level="WARNING"):
            self.assertEqual(self.call()["settings"], {})

    def test_user_settings_default_to_the_home_claude_folder(self):
        os.environ.pop("CLAUDE_CONFIG_DIR")
        home = self.dir / "home"
        (home / ".claude").mkdir(parents=True)
        (home / ".claude" / "settings.json").write_text(json.dumps({"apiKeyHelper": "~/bin/key.sh"}))
        saved_home = os.environ["HOME"]
        os.environ["HOME"] = str(home)
        try:
            self.assertEqual(self.call()["settings"], {"apiKeyHelper": "~/bin/key.sh"})
        finally:
            os.environ["HOME"] = saved_home
