from __future__ import annotations

import os
import re
import shutil
import tempfile
import unittest
from typing import Any, Callable, Dict, List, Mapping

from mitl.agents.runner import AgentCall


class IsolatedHome(unittest.TestCase):
    """Every test gets its own MITL_HOME, so nothing touches the person's real record."""

    def setUp(self) -> None:
        self._home = tempfile.mkdtemp(prefix="mitl-test-")
        self._saved = {k: os.environ.get(k) for k in ("MITL_HOME", "MITL", "MITL_INTERNAL")}
        os.environ["MITL_HOME"] = self._home
        for key in ("MITL", "MITL_INTERNAL"):
            os.environ.pop(key, None)

    def tearDown(self) -> None:
        for key, value in self._saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        shutil.rmtree(self._home, ignore_errors=True)


Responder = Callable[[AgentCall], Mapping[str, Any]]


class StubCaller:
    """Stands in for `claude -p`: answers each agent with a scripted responder and records every call."""

    def __init__(self, responders: Dict[str, Responder]):
        self.responders = responders
        self.calls: List[AgentCall] = []

    async def __call__(self, call: AgentCall) -> Mapping[str, Any]:
        self.calls.append(call)
        return self.responders[call.agent](call)

    def agents(self) -> List[str]:
        return [c.agent for c in self.calls]


def event_ids(prompt: str, block: str = "EVENTS") -> List[str]:
    section = prompt.split(f"<{block}>", 1)[1].split(f"</{block}>", 1)[0]
    return re.findall(r'"id": "(ev_[^"]+)"', section)
