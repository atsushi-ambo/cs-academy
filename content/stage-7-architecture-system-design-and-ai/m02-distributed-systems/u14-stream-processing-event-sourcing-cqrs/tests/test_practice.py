import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class TumbleWindowSum(unittest.TestCase):
    def test_buckets_out_of_order_events_by_event_time(self):
        events = [(5, 10), (22, 30), (9, 5), (10, 7)]
        self.assertEqual(practice.tumble_window_sum(events, 10), {0: 15, 10: 7, 20: 30})

    def test_empty_stream(self):
        self.assertEqual(practice.tumble_window_sum([], 60), {})


class RebuildAccountState(unittest.TestCase):
    def test_folds_deposits_and_valid_withdrawals(self):
        events = [
            {"type": "deposit", "amount": 100},
            {"type": "withdraw", "amount": 40},
            {"type": "withdraw", "amount": 90},
            {"type": "deposit", "amount": 15},
        ]
        self.assertEqual(
            practice.rebuild_account_state(events),
            {"balance": 75, "applied": 3},
        )

    def test_empty_log(self):
        self.assertEqual(practice.rebuild_account_state([]), {"balance": 0, "applied": 0})


class ApplyIdempotentPayments(unittest.TestCase):
    def test_deduplicates_events_and_copies_inputs(self):
        bal = {"u1": 100}
        seen = {"e0"}
        events = [
            {"event_id": "e0", "account": "u1", "delta": -50},
            {"event_id": "e1", "account": "u1", "delta": -30},
            {"event_id": "e1", "account": "u1", "delta": -30},
            {"event_id": "e2", "account": "u2", "delta": 40},
        ]
        new_bal, new_seen = practice.apply_idempotent_payments(bal, seen, events)
        self.assertEqual(new_bal, {"u1": 70, "u2": 40})
        self.assertEqual(new_seen, {"e0", "e1", "e2"})
        self.assertEqual(bal, {"u1": 100})
        self.assertEqual(seen, {"e0"})
