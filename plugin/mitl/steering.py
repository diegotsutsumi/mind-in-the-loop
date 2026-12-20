from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Literal, Optional, Sequence

from .domain import Move
from .store import SessionStore

Point = Literal["prompt", "tool"]

PREAMBLE = """Mind in the Loop is on for this session. You may receive short notes tagged
<mitl-move>. Each suggests how to work with the person so they keep thinking
while the work gets done. Treat them as advice:
- The person decides. Never refuse, delay or withhold work because of a note.
- If the person asks you to just do it, do it.
- Your team's instructions take precedence over a note.
- Act on a note in a peer's tone. Do not mention notes, scores or MITL
  unless the person asks."""

STANDING_KINDS = ("standing", "delegated")


@dataclass(frozen=True)
class Delivery:
    moves: List[Move]
    shadowed: List[Move]

    def render(self) -> str:
        return "\n\n".join(move.render() for move in self.moves)


HELD_REASON = "held: the fast path did not keep this move at the prompt; it is re-checked at the next delivery point"


def take(store: SessionStore, point: Point, *, shadow: bool, paused: bool, floors_only: bool,
         held_reason: str = HELD_REASON, standing_resend_every: int = 3) -> Delivery:
    """Pick the moves due at a delivery point and record their delivery. Paused sessions get nothing.

    At a prompt point a development move is delivered only if the fast path kept it this prompt
    (status "kept"); a pending one is held for the next delivery point. The same practice is never
    delivered on two consecutive prompts (AC4), and a standing move is re-sent at most once every
    ``standing_resend_every`` prompts (AC3). Floors and standing moves that are not re-sent are not held.
    """
    if paused:
        return Delivery([], [])
    prompt_point = store.next_prompt_point() if point == "prompt" else 0
    prev_practices = _practices_at_prompt(store, prompt_point) if point == "prompt" else set()
    pending = store.moves(["pending", "kept", "held"])
    standing = [m for m in store.moves(["delivered"]) if m.kind in STANDING_KINDS] if point == "prompt" else []

    def due(move: Move) -> bool:
        if floors_only and move.kind != "floor":
            return False
        if point == "tool":
            return move.deliver_at == "next_tool" or move.kind == "floor"
        return True

    chosen = [m for m in pending if due(m)]
    floors = [m for m in chosen if m.kind == "floor"]
    new_standing = [m for m in chosen if m.kind in STANDING_KINDS]
    delivered_dev: List[Move] = []
    held: List[Move] = []
    deduped: List[Move] = []
    superseded: List[Move] = []
    paced: List[Move] = []
    if point == "prompt":
        kept = [m for m in chosen if m.kind == "development" and m.status == "kept"]
        # Recency override: among competing kept moves, deliver the most significant (by the
        # trace's gate); recency breaks ties. The others are superseded, not delivered.
        winner = most_significant(store, kept)
        superseded.extend([m for m in kept if m is not winner])
        if winner is not None:
            if winner.practice in prev_practices:
                deduped.append(winner)
            else:
                delivered_dev.append(winner)
        held = [m for m in chosen if m.kind == "development" and m.status in ("pending", "held")]
    else:
        development = [m for m in chosen if m.kind == "development"]
        winner = most_significant(store, development)
        superseded = [m for m in development if m is not winner]
        delivered_dev = [winner] if winner is not None else []
    resend = [] if floors_only else [m for m in standing if m not in new_standing]
    if not floors_only and point == "prompt":
        resend, paced = [], []
        for move in standing:
            if move in new_standing:
                continue
            if move.practice in prev_practices or _within_pace(store, move, prompt_point, standing_resend_every):
                paced.append(move)
            else:
                resend.append(move)
    to_send = floors + delivered_dev + new_standing + resend

    with store.transaction():
        for move in superseded:
            store.set_move_status(move.id, "superseded")
            _note(store, move, "superseded", prompt_point=prompt_point if point == "prompt" else None)
        for move in held:
            store.set_move_status(move.id, "held")
            _note(store, move, "held", held_reason, prompt_point=prompt_point if point == "prompt" else None)
        for move in deduped:
            store.set_move_status(move.id, "held")
            _note(store, move, "held", "held: the practice was delivered on the previous prompt",
                 prompt_point=prompt_point if point == "prompt" else None)
        for move in floors + delivered_dev + new_standing + resend:
            status = "shadow" if shadow else "delivered"
            store.set_move_status(move.id, status)
            _note(store, move, status, prompt_point=prompt_point if point == "prompt" else None)
        for move in paced:
            _note(store, move, "held",
                 f"held: the standing move is paced to every {standing_resend_every} prompts",
                 prompt_point=prompt_point)

    if shadow:
        return Delivery([], to_send)
    return Delivery(to_send, [])


def _practices_at_prompt(store: SessionStore, prompt_point: int) -> set:
    """The practices delivered on the prompt point immediately before ``prompt_point``."""
    return {
        a.body.get("practice")
        for a in store.annotations(types=["delivery"])
        if a.body.get("prompt_point") == prompt_point - 1 and a.body.get("status") in ("delivered", "shadow")
        and a.body.get("practice") is not None
    }


def _within_pace(store: SessionStore, move: Move, prompt_point: int, every: int) -> bool:
    """True when a standing move was delivered within ``every - 1`` prompt points of this one."""
    last = max(
        (a.body.get("prompt_point", 0) for a in store.annotations(move.trace_id, ["delivery"])
         if a.body.get("status") in ("delivered", "shadow")),
        default=0,
    )
    return prompt_point - last < every


def gate_significance(store: SessionStore, move: Move) -> int:
    """A move's significance is its trace's gate: 'off' or unknown is 0, 'on' with more criteria is stronger."""
    if move.trace_id is None:
        return 0
    gate = store.latest(move.trace_id, "trace.gate")
    if gate is None or gate.body.get("suggested") == "off":
        return 0
    return 1 + len(gate.body.get("criteria", []))


def most_significant(store: SessionStore, moves: Sequence[Move]) -> Optional[Move]:
    """The strongest move (highest trace gate); recency breaks ties (the later-created move wins)."""
    best = max(enumerate(moves), key=lambda pair: (gate_significance(store, pair[1]), pair[0])) if moves else None
    return best[1] if best is not None else None


def expire_for_trace(store: SessionStore, trace_id: str) -> None:
    for move in store.moves(["pending", "delivered"], trace_id=trace_id):
        if move.status == "pending" or move.kind in STANDING_KINDS:
            status = "lifted" if move.kind in STANDING_KINDS and move.status == "delivered" else "expired"
            store.set_move_status(move.id, status)
            _note(store, move, status)


def expire_session(store: SessionStore) -> None:
    for move in store.moves(["pending", "delivered"]):
        if move.status == "pending" or move.kind in STANDING_KINDS:
            store.set_move_status(move.id, "expired")
            _note(store, move, "expired")


def lift(store: SessionStore, move_id: str) -> Optional[Move]:
    move = next((m for m in store.moves(["pending", "delivered"]) if m.id == move_id), None)
    if move is not None and move.kind in STANDING_KINDS:
        store.set_move_status(move.id, "lifted")
        _note(store, move, "lifted")
    return move


def _note(store: SessionStore, move: Move, status: str, detail: Optional[str] = None,
          prompt_point: Optional[int] = None) -> None:
    body: Dict[str, Any] = {"move": move.id, "status": status, "practice": move.practice}
    if detail is not None:
        body["detail"] = detail
    if prompt_point is not None:
        body["prompt_point"] = prompt_point
    store.annotate(move.trace_id, "delivery", "steering_queue", body)


def note(store: SessionStore, move: Move, status: str, detail: Optional[str] = None) -> None:
    """Record a delivery outcome on a move so /mitl why and the UI can show it."""
    _note(store, move, status, detail)
