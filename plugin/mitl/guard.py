from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Optional, Pattern, Tuple

from .spec import SpecPack

_CELL = re.compile(
    r"\b(frame|reason|judge|decide|create|monitor)\s*(?:\.|×|x|\*)\s*(structure|language|argument|novelty)\b",
    re.IGNORECASE,
)
_READING_WORDS = re.compile(
    r"\b(superhuman|cognition|cognitive (?:profile|level|reading)|(?:their|your|his|her) (?:level|score|profile|record)|"
    r"(?:at|below|above) (?:poor|partial|adequate)|development need|outcome ahead of evidence|mitl|mind in the loop|zombie)\b",
    re.IGNORECASE,
)
_BLOCKING: Tuple[Pattern[str], ...] = (
    re.compile(r"\brefuse\b", re.IGNORECASE),
    re.compile(r"\bwithhold\b", re.IGNORECASE),
    re.compile(r"\bstop working\b", re.IGNORECASE),
    re.compile(
        r"\b(?:do not|don't|never)\s+(?:do|complete|finish|implement|write|make|run|deliver)\s+"
        r"(?:the|any|this)\s+(?:work|task|change|code|request)",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:block|delay|hold up)\s+(?:the|their|his|her)\s+(?:work|task|merge|change|person|engineer|request)",
        re.IGNORECASE,
    ),
    re.compile(
        r"\buntil (?:they|the person|the engineer|the user|the lawyer)\s+(?:answers?|responds?|replies)\b.*\b(?:do not|don't)\b",
        re.IGNORECASE,
    ),
)
_URL = re.compile(r"https?://\S+")
_CODE = re.compile(r"`([^`]+)`")
_PATH = re.compile(r"(?<![\w/])(?:\.{0,2}/)?(?:[\w.-]+/)+[\w.-]+\.\w{1,6}\b")


@dataclass(frozen=True)
class MoveCandidate:
    text: str
    practice: str
    kind: str
    trace_id: Optional[str]


def check(
    candidate: MoveCandidate,
    *,
    spec: SpecPack,
    level: str,
    trace_text: str,
    development_moves_so_far: int,
) -> List[str]:
    """Return every reason the move may not be queued; empty means it passes. The guard never rewrites."""
    violations: List[str] = []
    text = candidate.text.strip()
    limits = spec["levels"]
    words = len(text.split())
    if not text:
        violations.append("empty move")
    if words > limits["move_max_words"]:
        violations.append(f"{words} words, limit {limits['move_max_words']}")
    if _CELL.search(text) or _READING_WORDS.search(text):
        violations.append("mentions a reading, level, score, cell or the framework")
    if any(p.search(text) for p in _BLOCKING):
        violations.append("tells the agent to refuse, block, delay or withhold work")
    foreign = [
        token
        for token in (*_URL.findall(text), *_CODE.findall(text), *_PATH.findall(text))
        if token.strip() and token.strip() not in trace_text
    ]
    if foreign:
        violations.append(f"commands, paths or URLs not in the trace: {foreign[:3]}")
    practice = spec.practice(candidate.practice)
    if practice is None:
        violations.append(f"unknown practice '{candidate.practice}'")
    elif candidate.kind == "floor" and not practice.get("floor"):
        violations.append("floor flags must use the floor_flag practice")
    elif candidate.kind == "delegated" and not practice.get("delegation"):
        violations.append("delegated moves must use the delegated_work practice")
    elif candidate.kind in ("development", "standing") and (practice.get("floor") or practice.get("delegation")):
        violations.append(f"practice '{candidate.practice}' is not a development practice")
    if candidate.kind in ("development", "standing"):
        if level == "light":
            violations.append("light engagement sends floor flags only")
        limit = limits["levels"].get(level, {}).get("development_moves_per_trace", 0)
        if candidate.kind == "development" and development_moves_so_far >= limit:
            violations.append(f"per-trace limit of {limit} development moves reached at {level}")
    return violations
