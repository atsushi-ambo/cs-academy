import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class VcHappensBefore(unittest.TestCase):
    def test_strict_precedence_equality_and_concurrency(self):
        self.assertTrue(practice.vc_happens_before({"a": 1}, {"a": 1, "b": 1}))
        self.assertFalse(practice.vc_happens_before({"a": 1}, {"a": 1, "b": 0}))
        self.assertFalse(practice.vc_happens_before({"a": 2, "b": 0}, {"a": 1, "b": 1}))
        self.assertFalse(practice.vc_happens_before({}, {}))


class DeliverCausal(unittest.TestCase):
    def test_reorders_reply_after_question(self):
        buf = [
            {"id": "m2", "sender": "bob", "vc": {"alice": 1, "bob": 1}},
            {"id": "m1", "sender": "alice", "vc": {"alice": 1, "bob": 0}},
        ]
        vc = {"alice": 0, "bob": 0}
        delivered, new_vc = practice.deliver_causal(buf, vc)
        self.assertEqual(delivered, ["m1", "m2"])
        self.assertEqual(new_vc, {"alice": 1, "bob": 1})
        self.assertEqual(vc, {"alice": 0, "bob": 0})

    def test_leaves_blocked_messages_undelivered(self):
        buf = [{"id": "future", "sender": "bob", "vc": {"alice": 2, "bob": 1}}]
        delivered, new_vc = practice.deliver_causal(buf, {"alice": 0, "bob": 0})
        self.assertEqual(delivered, [])
        self.assertEqual(new_vc, {"alice": 0, "bob": 0})


class DeliverTotalOrder(unittest.TestCase):
    def test_delivers_contiguous_and_stops_at_gap(self):
        msgs = [(3, "c"), (1, "a"), (2, "b"), (5, "e")]
        self.assertEqual(practice.deliver_total_order(msgs, 1), (["a", "b", "c"], 4))

    def test_ignores_stale_and_duplicate_sequences(self):
        msgs = [(1, "old"), (2, "first"), (2, "dup"), (3, "next")]
        self.assertEqual(practice.deliver_total_order(msgs, 2), (["first", "next"], 4))
