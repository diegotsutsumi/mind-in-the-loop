"""Scripted stand-ins for the three agents. Standard library only, so the fake `claude` binary can use it."""
from __future__ import annotations

import json
from typing import Any, Mapping

from mitl.agents.runner import AgentCall
from tests.helpers import event_ids

MOVE = "Before drafting the approval, ask the engineer what happens to the customer if the first charge timed out but went through."


def _block(prompt: str, name: str) -> Any:
    return json.loads(prompt.split(f"<{name}>\n", 1)[1].split(f"\n</{name}>", 1)[0])


class Script:
    """Scripted agents for one test. Tests change the fields to steer what the 'model' answers."""

    def __init__(self) -> None:
        self.kind = "code-review"
        self.tracer_action = "open"
        self.gate = "on"
        self.floor_status = "pass"
        self.outcome = "yes"
        self.situation = "ai_doing_everything"
        self.move = MOVE
        self.evaluator_fails = False
        self.fast_decision = "keep"
        self.no_work = False

    def tracer(self, call: AgentCall) -> Mapping[str, Any]:
        ids = event_ids(call.prompt)
        if self.no_work:
            return {"traces": [], "attribution": []}
        open_traces = _block(call.prompt, "OPEN_TRACES")
        if open_traces and self.tracer_action != "open":
            ref, action = open_traces[-1]["id"], self.tracer_action
        else:
            ref, action = "new-1", "open"
        return {"traces": [{"ref": ref, "action": action, "kind_of_work": self.kind, "phase": None,
                            "gate": {"suggested": self.gate, "criteria": ["judgment_sensitive_quality"]},
                            "event_ids": ids, "why": "scripted"}],
                "attribution": []}

    def evaluator(self, call: AgentCall) -> Mapping[str, Any]:
        if self.evaluator_fails:
            return {"nonsense": True}
        floors = _block(call.prompt, "FLOORS")
        floor_check = [{"criterion": f["id"], "status": self.floor_status, "why": "scripted"} for f in floors]
        if "outcome_ok" in call.schema["properties"]:
            return {"floor_check": floor_check, "outcome_ok": self.floor_status == "pass", "why": "scripted"}
        demand = [d["cell"] for d in _block(call.prompt, "DEMAND")]
        evidence = _block(call.prompt, "EVIDENCE")
        first = evidence[0] if evidence else None
        readings = [{"cell": c, "level": "no_evidence", "evidence": 0, "events": [], "quote": "", "why": ""} for c in demand]
        if first and "decide.argument" in demand:
            readings[demand.index("decide.argument")] = {"cell": "decide.argument", "level": "poor", "evidence": 1,
                                                         "events": [first["id"]], "quote": first["content"][:20], "why": "bare"}
        return {
            "operations": [{"event": first["id"], "ops": ["decide"]}] if first else [],
            "unread": [{"op": "frame", "why": "the AI framed it"}],
            "blind_reading": readings,
            "reconcile": [{"cell": c, "next_step": "state one reason tied to a criterion", "profile_note": ""} for c in demand],
            "floor_check": floor_check,
            "outcome_reading": {"status": "provisional", "criteria": [{"criterion": "functionality", "meets": self.outcome, "why": ""}]},
            "case_2x2": [{"cell": c, "case": "outcome_ahead" if self.outcome == "yes" else "development_need"} for c in demand],
            "situation": {"primary": self.situation, "also": []},
            "markers": [{"marker": "who_judges", "pole": "eroding", "event": first["id"] if first else ""}],
            "uptake": [{"term": "idempotent", "status": "introduced"}],
            "move_effect": [],
        }

    def recommender(self, call: AgentCall) -> Mapping[str, Any]:
        candidates = _block(call.prompt, "CANDIDATES")
        target = candidates[0]
        fast = "<NEW_PROMPT>" in call.prompt
        decision = self.fast_decision if fast else "move"
        return {"decision": decision, "target_cell": target["cell"], "practice": target["practices"][0], "standing": False,
                "rejected": [{"practice": "incident_based_probing", "why": "no surprise moment"}], "move": self.move,
                "deliver_at": "next_prompt", "expires": "trace_close", "lift": [], "why": "highest-stakes point"}
