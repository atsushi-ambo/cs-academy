import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class EffectiveWindowBytes(unittest.TestCase):
    def test_respects_min_of_cwnd_and_rwnd(self):
        self.assertEqual(practice.effective_window_bytes(10, 6000, 1000, 2500), 3500)
        self.assertEqual(practice.effective_window_bytes(4, 10000, 1000, 1500), 2500)
        self.assertEqual(practice.effective_window_bytes(2, 1500, 1000, 2000), 0)

    def test_invalid_mss(self):
        with self.assertRaises(ValueError):
            practice.effective_window_bytes(1, 1000, 0, 0)


class SimulateTcpAimd(unittest.TestCase):
    def test_slow_start_ca_dup_ack_and_timeout(self):
        events = ["ack", "ack", "ack", "ack", "dup_ack", "ack", "timeout"]
        cwnd, ssthresh, history = practice.simulate_tcp_aimd(events, 1, 8)
        self.assertEqual(
            history,
            [(2, 8), (4, 8), (8, 8), (9, 8), (4, 4), (5, 4), (1, 2)],
        )
        self.assertEqual((cwnd, ssthresh), (1, 2))

    def test_unknown_event_raises(self):
        with self.assertRaises(ValueError):
            practice.simulate_tcp_aimd(["bogus"], 1, 4)


class SlidingWindowTrace(unittest.TestCase):
    def test_advances_monotonically_and_ignores_stale_acks(self):
        batches = practice.sliding_window_trace(7, 3, [2, 2, 1, 4, 8])
        self.assertEqual(
            batches,
            [
                [1, 2, 3],
                [4],
                [],
                [],
                [5, 6],
                [7],
            ],
        )

    def test_invalid_window_size(self):
        with self.assertRaises(ValueError):
            practice.sliding_window_trace(5, 0, [])
