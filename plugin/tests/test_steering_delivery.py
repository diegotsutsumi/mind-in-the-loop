from __future__ import annotations

import unittest
from mitl import session, steering
from mitl.domain import Move
from mitl.store import SessionStore
from tests.helpers import IsolatedHome

class SteeringDeliveryTest(IsolatedHome):
    def test_move_is_delivered_and_rendered_in_context(self):
        key = "k"
        store = SessionStore(key)
        move = Move(
            id="mv_1",
            session=key,
            trace_id="tr_1",
            kind="development",
            practice="generate_first",
            text="Ask the person for the risk assessment before listing risks.",
            deliver_at="next_prompt",
            expires="next_delivery",
            status="pending",
        )
        store.enqueue(move)

        # Simulate a delivery point where the move is due
        delivery = steering.take(store, "prompt", shadow=False, paused=False, floors_only=False)

        self.assertEqual(len(delivery.moves), 1)
        rendered = delivery.moves[0].render()
        self.assertIn('<mitl-move id="mv_1"', rendered)
        self.assertIn("Ask the person for the risk assessment", rendered)

        # The move status must be updated to delivered
        stored = next(m for m in store.moves(["delivered"]) if m.id == "mv_1")
        self.assertEqual(stored.status, "delivered")

    def test_shadow_mode_prevents_delivery_to_main_agent(self):
        key = "k2"
        store = SessionStore(key)
        move = Move(
            id="mv_2",
            session=key,
            trace_id="tr_2",
            kind="development",
            practice="generate_first",
            text="Probe for missing context.",
            deliver_at="next_prompt",
            expires="next_delivery",
            status="pending",
        )
        store.enqueue(move)

        delivery = steering.take(store, "prompt", shadow=True, paused=False, floors_only=False)

        # In shadow mode the main agent receives nothing
        self.assertEqual(len(delivery.moves), 0)
        self.assertEqual(len(delivery.shadowed), 1)
        self.assertEqual(delivery.shadowed[0].id, "mv_2")

        # The move status is still marked as shadow, not delivered
        stored = next(m for m in store.moves(["shadow"]) if m.id == "mv_2")
        self.assertEqual(stored.status, "shadow")

    def test_floors_only_filters_non_floor_moves(self):
        key = "k3"
        store = SessionStore(key)
        floor_move = Move(
            id="mv_f",
            session=key,
            trace_id="tr_3",
            kind="floor",
            practice="floor_flag",
            text="Tell the person CI is not green.",
            deliver_at="next_tool",
            expires="trace_close",
            status="pending",
        )
        dev_move = Move(
            id="mv_d",
            session=key,
            trace_id="tr_3",
            kind="development",
            practice="generate_first",
            text="Ask for risk assessment.",
            deliver_at="next_prompt",
            expires="next_delivery",
            status="pending",
        )
        store.enqueue(floor_move)
        store.enqueue(dev_move)

        delivery = steering.take(store, "tool", shadow=False, paused=False, floors_only=True)

        self.assertEqual(len(delivery.moves), 1)
        self.assertEqual(delivery.moves[0].id, "mv_f")


if __name__ == "__main__":
    unittest.main()
