import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class TokenBucketAllow(unittest.TestCase):
    def test_burst_and_refill(self):
        state = {"tokens": 2.0, "last_refill": 0.0}
        self.assertTrue(practice.token_bucket_allow(state, 0.0, 2, 1.0))
        self.assertTrue(practice.token_bucket_allow(state, 0.0, 2, 1.0))
        self.assertFalse(practice.token_bucket_allow(state, 0.5, 2, 1.0))
        self.assertTrue(practice.token_bucket_allow(state, 1.0, 2, 1.0))

    def test_invalid_inputs(self):
        state = {"tokens": 1.0, "last_refill": 0.0}
        for args in ((state, 0, 0, 1), (state, 0, 5, -1), (state, 0, 5, 1, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.token_bucket_allow(*args)


class SlidingWindowLogAllow(unittest.TestCase):
    def test_evicts_and_enforces(self):
        logs = []
        self.assertTrue(practice.sliding_window_log_allow(logs, 1, 10, 2))
        self.assertTrue(practice.sliding_window_log_allow(logs, 5, 10, 2))
        self.assertFalse(practice.sliding_window_log_allow(logs, 9, 10, 2))
        self.assertTrue(practice.sliding_window_log_allow(logs, 11, 10, 2))
        self.assertEqual(logs, [5, 11])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            practice.sliding_window_log_allow([], 10, 0, 5)
        with self.assertRaises(ValueError):
            practice.sliding_window_log_allow([], 10, 5, -1)


class RateLimitHeaders(unittest.TestCase):
    def test_headers_and_clamping(self):
        self.assertEqual(
            practice.rate_limit_headers(100, 42, 1700000060),
            {
                "X-RateLimit-Limit": "100",
                "X-RateLimit-Remaining": "42",
                "X-RateLimit-Reset": "1700000060",
            },
        )
        self.assertEqual(
            practice.rate_limit_headers(100, -5, 1700000060)["X-RateLimit-Remaining"],
            "0",
        )

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            practice.rate_limit_headers(-1, 0, 100)
        with self.assertRaises(ValueError):
            practice.rate_limit_headers(10, 0, -1)
