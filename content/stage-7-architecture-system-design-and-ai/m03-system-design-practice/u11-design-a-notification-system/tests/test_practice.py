import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class DedupeEvent(unittest.TestCase):
    def test_first_and_duplicate(self):
        seen = set()
        self.assertTrue(practice.dedupe_event(seen, "evt-1"))
        self.assertFalse(practice.dedupe_event(seen, "evt-1"))
        self.assertTrue(practice.dedupe_event(seen, "evt-2"))

    def test_invalid_id(self):
        for bad in ("", None, 123):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                practice.dedupe_event(set(), bad)


class BackoffDelay(unittest.TestCase):
    def test_exponential_and_cap(self):
        self.assertEqual(practice.backoff_delay(0, 1, 60), 1)
        self.assertEqual(practice.backoff_delay(3, 2, 60), 16)
        self.assertEqual(practice.backoff_delay(10, 2, 60), 60)

    def test_invalid_inputs(self):
        for args in ((-1, 1, 60), (True, 1, 60), (0, 0, 60), (0, 10, 5)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.backoff_delay(*args)


class RouteNotification(unittest.TestCase):
    def test_routes_opted_in_and_dedupes(self):
        prefs = {"u1": {"push", "email"}}
        seen = set()
        ev = {"id": "e1", "user_id": "u1", "channels": ["push", "sms", "email"]}
        self.assertEqual(
            practice.route_notification(ev, prefs, seen),
            [("push", "u1", "e1"), ("email", "u1", "e1")],
        )
        self.assertEqual(practice.route_notification(ev, prefs, seen), [])
        ev2 = {"id": "e2", "user_id": "u2", "channels": ["push"]}
        self.assertEqual(practice.route_notification(ev2, prefs, seen), [])
