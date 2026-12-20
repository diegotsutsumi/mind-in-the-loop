from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from ..domain import scale_rank
from ..spec import SpecPack, Template
from .runner import DATA_NOTICE, AgentCall, block

STEERABLE_CASES = ("outcome_ahead", "development_need")


@dataclass(frozen=True)
class Candidate:
    cell: str
    gap: int
    case: Optional[str]
    reading: str
    next_step: str
    practices: Tuple[str, ...]


def candidates(
    spec: SpecPack,
    demand: Mapping[str, str],
    readings: Sequence[Mapping[str, Any]],
    cases: Sequence[Mapping[str, Any]],
    reconcile: Sequence[Mapping[str, Any]],
    disputed_cells: Sequence[str] = (),
) -> List[Candidate]:
    """Demanded cells where the person's evidence is below demand, largest gap first (procedure step 4)."""
    reading_by = {r["cell"]: r for r in readings}
    case_by = {c["cell"]: c["case"] for c in cases}
    step_by = {r["cell"]: r["next_step"] for r in reconcile}
    coverage = spec["coverage"]["cells"]
    found = []
    for order, (cell, required) in enumerate(demand.items()):
        if cell in disputed_cells:
            continue
        level = reading_by.get(cell, {}).get("level", "no_evidence")
        case = case_by.get(cell)
        gap = scale_rank(required) - scale_rank(level)
        if gap <= 0 or (case is not None and case not in STEERABLE_CASES):
            continue
        found.append((gap, -order, Candidate(cell, gap, case, level, step_by.get(cell, ""), tuple(coverage.get(cell, ())))))
    return [c for _, _, c in sorted(found, key=lambda item: (item[0], item[1]), reverse=True)]


SCHEMA: Dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["decision", "target_cell", "practice", "standing", "rejected", "move", "deliver_at", "expires", "lift", "why"],
    "properties": {
        "decision": {"type": "string", "enum": ["move", "none", "keep"]},
        "target_cell": {"type": ["string", "null"]},
        "practice": {"type": ["string", "null"]},
        "standing": {"type": "boolean"},
        "rejected": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["practice", "why"],
            "properties": {"practice": {"type": "string"}, "why": {"type": "string"}},
        }},
        "move": {"type": "string"},
        "deliver_at": {"type": "string", "enum": ["next_prompt", "next_tool"]},
        "expires": {"type": "string", "enum": ["next_delivery", "trace_close", "session_end"]},
        "lift": {"type": "array", "items": {"type": "string"}},
        "why": {"type": "string"},
    },
}


def build_call(
    *,
    spec: SpecPack,
    template: Template,
    kind_id: Optional[str],
    model: str,
    timeout_s: float,
    level: str,
    situation: Mapping[str, Any],
    markers: Sequence[Mapping[str, Any]],
    found: Sequence[Candidate],
    standing: Sequence[Mapping[str, Any]],
    recent: Sequence[Mapping[str, Any]],
    closing: bool,
    new_prompt: Optional[str] = None,
    pending: Optional[Mapping[str, Any]] = None,
    recent_person: Sequence[str] = (),
) -> AgentCall:
    kind = template.kind(kind_id) or {}
    wanted = {p for c in found for p in c.practices} | set(spec["coverage"]["at_any_cell"])
    practices = [p for p in spec["practices"]["practices"] if p["id"] in wanted]
    system = spec.system(
        "recommender",
        spec.prompt("recommender"),
        block("ROLE", spec["role"]),
        block("SITUATIONS", spec["situations"]["situations"]),
        block("LEVELS", spec["levels"]["levels"]),
    )
    parts = [
        DATA_NOTICE,
        block("WORK", {"kind_of_work": kind.get("name"), "stakes": kind.get("stakes"), "trace_closing": closing}),
        block("ENGAGEMENT_LEVEL", level),
        block("SITUATION", situation),
        block("MARKERS_SEEN", markers),
        block("CANDIDATES", [
            {"cell": c.cell, "case": c.case, "gap": c.gap, "next_step": c.next_step, "practices": list(c.practices)}
            for c in found
        ]),
        block("ALWAYS_AVAILABLE_PRACTICES", spec["coverage"]["at_any_cell"]),
        block("PRACTICES", practices),
        block("STANDING_MOVES", standing),
        block("RECENT_MOVES", recent),
    ]
    if new_prompt is not None:
        parts.append(block("PENDING_MOVE", pending or "none"))
        parts.append(block("NEW_PROMPT", new_prompt))
        if recent_person:
            parts.append(block("RECENT_PERSON_MESSAGES", list(recent_person)))
    return AgentCall("recommender", model, system, "\n\n".join(parts), SCHEMA, timeout_s)


def make_check(spec: SpecPack, found: Sequence[Candidate], fast: bool, has_pending: bool, standing_ids: Sequence[str]):
    by_cell = {c.cell: c for c in found}
    always = set(spec["coverage"]["at_any_cell"])

    def check(output: Mapping[str, Any]) -> List[str]:
        problems: List[str] = []
        decision = output["decision"]
        if decision == "keep" and not (fast and has_pending):
            problems.append("'keep' is only valid on the fast path with a pending move")
        if decision == "move":
            cell = output["target_cell"]
            if cell not in by_cell:
                problems.append(f"target_cell must be one of {sorted(by_cell)}")
            elif output["practice"] not in set(by_cell[cell].practices) | always:
                problems.append(f"practice '{output['practice']}' is not offered for {cell}")
            if not output["move"].strip():
                problems.append("a move needs text")
        problems.extend(f"cannot lift unknown standing move '{m}'" for m in output["lift"] if m not in standing_ids)
        return problems

    return check
