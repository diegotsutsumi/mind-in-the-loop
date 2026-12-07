from __future__ import annotations

from dataclasses import dataclass
from typing import List, Literal, Optional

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


def take(store: SessionStore, point: Point, *, shadow: bool, paused: bool, floors_only: bool) -> Delivery:
    """Pick the moves due at a delivery point and record their delivery. Paused sessions get nothing."""
    if paused:
        return Delivery([], [])
    pending = store.moves(["pending"])
    standing = [m for m in store.moves(["delivered"]) if m.kind in STANDING_KINDS] if point == "prompt" else []

    def due(move: Move) -> bool:
        if floors_only and move.kind != "floor":
            return False
        if point == "tool":
            return move.deliver_at == "next_tool" or move.kind == "floor"
        return True

    chosen = [m for m in pending if due(m)]
    floors = [m for m in chosen if m.kind == "floor"]
    development = [m for m in chosen if m.kind == "development"][-1:]
    superseded = [m for m in chosen if m.kind == "development" and m not in development]
    new_standing = [m for m in chosen if m.kind in STANDING_KINDS]
    resend = [] if floors_only else [m for m in standing if m not in new_standing]
    to_send = floors + development + new_standing + resend

    with store.transaction():
        for move in superseded:
            store.set_move_status(move.id, "superseded")
            _note(store, move, "superseded")
        for move in floors + development + new_standing:
            status = "shadow" if shadow else "delivered"
            store.set_move_status(move.id, status)
            _note(store, move, status)

    if shadow:
        return Delivery([], to_send)
    return Delivery(to_send, [])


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


def _note(store: SessionStore, move: Move, status: str) -> None:
    store.annotate(move.trace_id, "delivery", "steering_queue", {"move": move.id, "status": status})
