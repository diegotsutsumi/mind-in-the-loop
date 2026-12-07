"""Engagement as automation grows: turns patterns of zombie engagement into proposals for the person."""
from __future__ import annotations

from typing import Any, List, Mapping, Optional, Sequence

from .domain import LEVELS
from .record import KindTrace, Proposal, Record
from .spec import SpecPack, Template
from .store import new_id

FLOOR_BAD = ("at_risk", "fail")


def floors_ok(floor_check: Sequence[Mapping[str, Any]]) -> bool:
    return not any(f["status"] in FLOOR_BAD for f in floor_check)


def outcome_ok(outcome: Optional[Mapping[str, Any]], cases: Sequence[Mapping[str, Any]]) -> bool:
    criteria = (outcome or {}).get("criteria", [])
    weak_cases = sum(c["case"] in ("development_need", "beyond_cognition") for c in cases)
    return not any(c["meets"] == "no" for c in criteria) and weak_cases * 2 < max(1, len(cases))


def is_zombie_trace(
    spec: SpecPack,
    situation: Optional[Mapping[str, Any]],
    cases: Sequence[Mapping[str, Any]],
    markers: Sequence[Mapping[str, Any]],
) -> bool:
    rule = spec["engagement"]["zombie_trace"]
    if not situation or situation.get("primary") != rule["situation"]:
        return False
    read = [c for c in cases if c["case"] != "held"]
    if not read:
        return False
    absent = sum(c["case"] in ("outcome_ahead", "development_need") for c in read) / len(read)
    eroding = sum(m["pole"] == "eroding" for m in markers)
    enhancing = sum(m["pole"] == "enhancing" for m in markers)
    return absent >= rule["min_share_outcome_ahead"] and (eroding >= enhancing or not rule["eroding_at_least_enhancing"])


def _raised(level: str) -> str:
    return LEVELS[min(LEVELS.index(level) + 1, len(LEVELS) - 1)] if level in LEVELS else "strong"


def review_kind(spec: SpecPack, record: Record, template: Template, kind_id: str) -> Optional[Proposal]:
    """Propose at most one change for a kind of work, from closed traces since the last proposal about it."""
    kind = template.kind(kind_id)
    if kind is None:
        return None
    previous = record.proposals(template=template.id, kind=kind_id)
    if any(p.status == "open" for p in previous):
        return None
    since = max((p.created_ts for p in previous), default=0.0)
    pattern = spec["engagement"]["zombie_pattern"]
    history: List[KindTrace] = record.kind_traces(template.id, kind_id, pattern["window_traces"], since=since)
    role = template.human_role(kind_id)

    if role == "delegated":
        failed = [t.trace_id for t in history if t.human_role == "delegated" and not t.floors_ok]
        if failed:
            return _proposal(template, kind_id, "take_back",
                             f"Delegated {kind['name'].lower()} failed its floors in {len(failed)} trace(s); it needs you again.",
                             {"traces": failed})
        return None

    engaged = [t for t in history if t.human_role == "engaged"]
    if len(engaged) < pattern["min_closed_traces"]:
        return None
    zombies = [t for t in engaged if t.zombie]
    if len(zombies) / len(engaged) < pattern["min_zombie_share"]:
        return None
    evidence = {"traces": [t.trace_id for t in engaged], "zombie_traces": [t.trace_id for t in zombies]}
    holds = all(t.outcome_ok and t.floors_ok for t in zombies)
    if holds and kind.get("delegable", True):
        return _proposal(
            template, kind_id, "delegate",
            f"In {len(zombies)} of your last {len(engaged)} {kind['name'].lower()} traces you accepted the AI's work "
            "without framing or judging it, and the outcomes still held. Delegate this work to the AI and spend your "
            "attention on work that still needs you.",
            evidence,
        )
    reason = (kind.get("not_delegable_reason") or "this work cannot be delegated") if holds else "the outcomes fell short"
    target = _raised(str(kind.get("engagement", "standard")))
    return _proposal(
        template, kind_id, "re_engage",
        f"In {len(zombies)} of your last {len(engaged)} {kind['name'].lower()} traces you accepted the AI's work without "
        f"framing or judging it, and {reason}. Raise engagement to {target} so this work gets your mind back.",
        {**evidence, "engagement": target},
    )


def _proposal(template: Template, kind_id: str, type_: str, rationale: str, evidence: Mapping[str, Any]) -> Proposal:
    return Proposal(id=new_id("pr"), template=template.id, kind=kind_id, type=type_, status="open",
                    rationale=rationale, evidence=dict(evidence))


def override_for(proposal: Proposal) -> Mapping[str, Any]:
    """The template override that accepting a proposal applies for the person's own sessions."""
    if proposal.type == "delegate":
        return {"human_role": "delegated"}
    if proposal.type == "take_back":
        return {"human_role": "engaged"}
    return {"engagement": proposal.evidence.get("engagement", "strong"), "human_role": "engaged"}


DELEGATED_MOVE = (
    "The person has delegated this kind of work to you. Carry it end to end without asking them to review each "
    "step, run the checks it needs, and tell them only about checks that fail."
)
