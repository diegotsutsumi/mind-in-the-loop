#!/usr/bin/env python3
"""Fake `claude -p` for end-to-end tests: checks the runner's isolation flags, answers with the scripted agents."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from mitl.agents.runner import AgentCall  # noqa: E402
from tests.script import Script  # noqa: E402


def flag(name: str) -> str:
    return sys.argv[sys.argv.index(name) + 1]


def main() -> int:
    if os.environ.get("MITL_INTERNAL") != "1" or flag("--tools") != "" or flag("--setting-sources") != "":
        print("agent call is not isolated", file=sys.stderr)
        return 3
    schema = json.loads(flag("--json-schema"))
    props = schema["properties"]
    agent = "tracer" if "traces" in props else "recommender" if "decision" in props else "evaluator"
    script = Script()
    for key, value in json.loads(os.environ.get("MITL_FAKE_SCRIPT", "{}")).items():
        setattr(script, key, value)
    output = getattr(script, agent)(AgentCall(agent, flag("--model"), flag("--system-prompt"), sys.stdin.read(), schema, 1))
    with open(os.environ["MITL_FAKE_LOG"], "a") as log:
        log.write(agent + "\n")
    print(json.dumps({"type": "result", "is_error": False, "structured_output": output}))
    return 0


sys.exit(main())
