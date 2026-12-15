import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class EvaluateCircuitBreaker(unittest.TestCase):
    def test_trips_rejects_recovers_and_reopens_on_half_open_fail(self):
        events = [
            (0, False),
            (1, False),
            (2, True),
            (4, True),
            (6, False),
            (7, True),
            (12, True),
        ]
        state, allowed, rejected = practice.evaluate_circuit_breaker(events, 2, 5)
        self.assertEqual(state, "closed")
        self.assertEqual(allowed, 4)
        self.assertEqual(rejected, 3)

    def test_invalid_threshold(self):
        with self.assertRaises(ValueError):
            practice.evaluate_circuit_breaker([], 0, 5)


class BulkheadDispatch(unittest.TestCase):
    def test_isolates_saturated_dependency_from_healthy_one(self):
        limits = {"payments": 2, "catalog": 2}
        requests = [
            ("acquire", "payments"),
            ("acquire", "payments"),
            ("acquire", "payments"),
            ("acquire", "catalog"),
            ("release", "payments"),
            ("acquire", "payments"),
        ]
        result = practice.bulkhead_dispatch(requests, limits)
        self.assertEqual(
            result,
            {
                "accepted": 4,
                "rejected": 1,
                "active": {"payments": 2, "catalog": 1},
            },
        )
        self.assertEqual(limits, {"payments": 2, "catalog": 2})

    def test_unknown_service_raises(self):
        with self.assertRaises(KeyError):
            practice.bulkhead_dispatch([("acquire", "unknown")], {"catalog": 1})


class JitteredRetrySchedule(unittest.TestCase):
    def test_full_jitter_respects_exponential_cap(self):
        delays = practice.jittered_retry_schedule(0.5, 3.0, 4, [0.5, 0.25, 0.8, 0.5])
        self.assertEqual(delays, [0.25, 0.25, 1.6, 1.5])

    def test_validates_inputs(self):
        with self.assertRaises(ValueError):
            practice.jittered_retry_schedule(1.0, 4.0, 2, [1.2, 0.5])
        with self.assertRaises(ValueError):
            practice.jittered_retry_schedule(1.0, 4.0, 3, [0.5, 0.5])
