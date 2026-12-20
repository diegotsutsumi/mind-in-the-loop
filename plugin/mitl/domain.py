from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Optional, Tuple

Actor = Literal["person", "ai", "tool", "subagent"]
EventKind = Literal["message", "tool_call", "tool_result", "file_change", "marker"]
Level = Literal["light", "standard", "strong"]
Attribution = Literal["person", "ai", "ai_with_person_changes", "ai_accepted_with_reasons"]
TraceState = Literal["candidate", "open", "closing", "closed", "dropped", "delegated"]
MoveKind = Literal["development", "floor", "standing", "delegated"]
MoveStatus = Literal["pending", "kept", "held", "delivered", "expired", "superseded", "shadow", "lifted", "rejected"]
DeliverAt = Literal["next_prompt", "next_tool", "trace_close"]
Expiry = Literal["next_delivery", "trace_close", "session_end"]
HumanRole = Literal["engaged", "delegated"]
ProposalType = Literal["delegate", "re_engage", "take_back"]

LEVELS: Tuple[Level, ...] = ("light", "standard", "strong")
SCALE: Tuple[str, ...] = ("no_evidence", "poor", "partial", "adequate", "superhuman")


def scale_rank(level: str) -> int:
    return SCALE.index(level) if level in SCALE else 0


@dataclass(frozen=True)
class Event:
    id: str
    session: str
    ts: str
    actor: Actor
    kind: EventKind
    content: str
    meta: dict = field(default_factory=dict)
    seq: Optional[int] = None


@dataclass(frozen=True)
class Move:
    id: str
    session: str
    trace_id: Optional[str]
    kind: MoveKind
    practice: str
    text: str
    deliver_at: DeliverAt
    expires: Expiry
    status: MoveStatus = "pending"
    decision_id: Optional[str] = None

    def render(self) -> str:
        return (
            f'<mitl-move id="{self.id}" practice="{self.practice}" expires="{self.expires}">\n'
            f"{self.text}\n</mitl-move>"
        )
