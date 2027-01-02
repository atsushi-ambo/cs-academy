import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ParseSseStream(unittest.TestCase):
    def test_single_and_default_fields(self):
        raw = "data: hello world\n\n"
        self.assertEqual(
            practice.parse_sse_stream(raw),
            [{"event": "message", "data": "hello world", "id": None}],
        )

    def test_crlf_comments_and_multiline_data(self):
        raw = (
            ": keep-alive\r\n\r\n"
            "event: deploy\r\n"
            "id: 42\r\n"
            "data: first\r\n"
            "data:  second\r\n\r\n"
        )
        self.assertEqual(
            practice.parse_sse_stream(raw),
            [{"event": "deploy", "data": "first\n second", "id": "42"}],
        )

    def test_skips_blocks_without_data(self):
        raw = ": only comment\n\nevent: ping\nid: 9\n\n"
        self.assertEqual(practice.parse_sse_stream(raw), [])

    def test_field_without_colon_and_empty_input(self):
        self.assertEqual(practice.parse_sse_stream(""), [])
        self.assertEqual(
            practice.parse_sse_stream("data\n\n"),
            [{"event": "message", "data": "", "id": None}],
        )


class ApplyBackpressure(unittest.TestCase):
    def test_drop_newest_does_not_mutate_input(self):
        original = ["a", "b"]
        result = practice.apply_backpressure(original, ["c", "d"], 2, "drop_newest")
        self.assertEqual(original, ["a", "b"])
        self.assertEqual(result, {"queue": ["a", "b"], "accepted": 0, "dropped": 2})

    def test_drop_oldest_evicts_head(self):
        original = ["a"]
        result = practice.apply_backpressure(original, ["b", "c", "d"], 2, "drop_oldest")
        self.assertEqual(original, ["a"])
        self.assertEqual(result, {"queue": ["c", "d"], "accepted": 3, "dropped": 2})

    def test_reject_counts_overflow(self):
        result = practice.apply_backpressure([], [1, 2, 3], 2, "reject")
        self.assertEqual(result, {"queue": [1, 2], "accepted": 2, "dropped": 1})

    def test_invalid_inputs_raise_value_error(self):
        with self.assertRaises(ValueError):
            practice.apply_backpressure([], [1], 0, "drop_newest")
        with self.assertRaises(ValueError):
            practice.apply_backpressure([], [1], -2, "reject")
        with self.assertRaises(ValueError):
            practice.apply_backpressure([], [1], 2, "block")


class RoutePubsubMessages(unittest.TestCase):
    def test_routes_in_event_order_and_keeps_idle_clients(self):
        subs = {"c1": ["alerts", "metrics"], "c2": ["metrics"], "c3": ["audit"]}
        events = [
            {"topic": "alerts", "payload": "e1"},
            {"topic": "metrics", "payload": "e2"},
            {"topic": "alerts", "payload": "e3"},
        ]
        self.assertEqual(
            practice.route_pubsub_messages(subs, events),
            {"c1": ["e1", "e2", "e3"], "c2": ["e2"], "c3": []},
        )

    def test_deduplicates_repeated_topic_subscriptions(self):
        subs = {"c1": ["ops", "ops", "ops"]}
        events = [{"topic": "ops", "payload": "restart"}]
        self.assertEqual(practice.route_pubsub_messages(subs, events), {"c1": ["restart"]})

    def test_empty_events_and_subscriptions(self):
        self.assertEqual(practice.route_pubsub_messages({}, [{"topic": "a", "payload": "1"}]), {})
        self.assertEqual(practice.route_pubsub_messages({"c1": ["a"]}, []), {"c1": []})


if __name__ == "__main__":
    unittest.main()
