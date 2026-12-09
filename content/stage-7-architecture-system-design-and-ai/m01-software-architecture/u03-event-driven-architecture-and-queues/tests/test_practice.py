import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class PublishEvent(unittest.TestCase):
    def test_delivers_to_all_subscribers_in_order(self):
        subs = {"order.created": ["email", "billing", "analytics"]}
        result = practice.publish_event(subs, "order.created", {"id": 1})
        self.assertEqual(
            result,
            [("email", {"id": 1}), ("billing", {"id": 1}), ("analytics", {"id": 1})],
        )
        self.assertEqual(subs, {"order.created": ["email", "billing", "analytics"]})

    def test_missing_or_empty_topic(self):
        self.assertEqual(practice.publish_event({"a": []}, "a", "evt"), [])
        self.assertEqual(practice.publish_event({"a": ["s1"]}, "b", "evt"), [])


class ApplyIdempotentCharges(unittest.TestCase):
    def test_skips_preexisting_and_duplicate_keys_without_mutating(self):
        seen = {"k0"}
        events = [
            {"key": "k0", "amount": 100},
            {"key": "k1", "amount": 25},
            {"key": "k2", "amount": 40},
            {"key": "k1", "amount": 25},
        ]
        total, updated = practice.apply_idempotent_charges(events, seen)
        self.assertEqual(total, 65)
        self.assertEqual(updated, {"k0", "k1", "k2"})
        self.assertEqual(seen, {"k0"})

    def test_empty_events(self):
        total, updated = practice.apply_idempotent_charges([], {"a"})
        self.assertEqual(total, 0)
        self.assertEqual(updated, {"a"})


class BoundedQueueSim(unittest.TestCase):
    def test_fifo_backpressure_and_empty_dequeue(self):
        events = [
            ("dequeue",),
            ("enqueue", "a"),
            ("enqueue", "b"),
            ("enqueue", "c"),
            ("dequeue",),
            ("enqueue", "d"),
        ]
        results, remaining = practice.bounded_queue_sim(events, 2)
        self.assertEqual(results, ["empty", "accepted", "accepted", "rejected", "a", "accepted"])
        self.assertEqual(remaining, ["b", "d"])

    def test_zero_capacity_rejects_all(self):
        results, remaining = practice.bounded_queue_sim([("enqueue", "x"), ("dequeue",)], 0)
        self.assertEqual(results, ["rejected", "empty"])
        self.assertEqual(remaining, [])


class ProcessWithDlq(unittest.TestCase):
    def test_retries_transient_failures_and_routes_poison_to_dlq(self):
        attempts = {"m1": 0, "m2": 0, "m3": 0}
        messages = [
            {"id": "m1", "payload": "ok"},
            {"id": "m2", "payload": "flaky"},
            {"id": "m3", "payload": "poison"},
        ]

        def handler(msg):
            attempts[msg["id"]] += 1
            if msg["id"] == "m1":
                return True
            if msg["id"] == "m2":
                if attempts["m2"] == 1:
                    raise RuntimeError("temporary")
                return True
            return False

        result = practice.process_with_dlq(messages, handler, 3)
        self.assertEqual(
            result,
            {
                "processed": ["m1", "m2"],
                "dlq": [{"id": "m3", "payload": "poison", "attempts": 3}],
            },
        )
        self.assertEqual(attempts, {"m1": 1, "m2": 2, "m3": 3})

    def test_invalid_max_attempts(self):
        with self.assertRaisesRegex(ValueError, "^invalid max_attempts$"):
            practice.process_with_dlq([], lambda m: True, 0)
