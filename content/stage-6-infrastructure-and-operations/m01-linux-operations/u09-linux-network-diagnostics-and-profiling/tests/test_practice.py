import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class DetectNicDrops(unittest.TestCase):
    def test_positive_deltas_sorted_and_non_drop_ignored(self):
        before = {"rx_packets": 100, "rx_dropped": 5, "tx_dropped": 1, "rx_missed_errors": 2}
        after = {
            "rx_packets": 900,
            "rx_dropped": 5,
            "tx_dropped": 4,
            "rx_missed_errors": 7,
            "rx_crc_errors": 1,
        }
        self.assertEqual(
            practice.detect_nic_drops(before, after),
            {
                "has_drops": True,
                "deltas": {"rx_crc_errors": 1, "rx_missed_errors": 5, "tx_dropped": 3},
            },
        )

    def test_no_drops(self):
        stats = {"rx_dropped": 10, "rx_missed_errors": 0, "tx_bytes": 500}
        self.assertEqual(
            practice.detect_nic_drops(stats, {"rx_dropped": 10, "rx_missed_errors": 0, "tx_bytes": 900}),
            {"has_drops": False, "deltas": {}},
        )

    def test_counter_decrease_raises_value_error(self):
        with self.assertRaises(ValueError):
            practice.detect_nic_drops({"rx_dropped": 10}, {"rx_dropped": 9})
        with self.assertRaises(ValueError):
            practice.detect_nic_drops({"tx_errors": 3}, {})


class SummarizeSocketStates(unittest.TestCase):
    def test_counts_sorted_and_either_queue_congested(self):
        sockets = [
            {"state": "LISTEN", "recv_q": 0, "send_q": 0},
            {"state": "ESTAB", "recv_q": 1024, "send_q": 0},
            {"state": "ESTAB", "recv_q": 0, "send_q": 256},
            {"state": "CLOSE-WAIT", "recv_q": 0, "send_q": 0},
        ]
        self.assertEqual(
            practice.summarize_socket_states(sockets),
            {
                "counts": {"CLOSE-WAIT": 1, "ESTAB": 2, "LISTEN": 1},
                "congested": 2,
            },
        )

    def test_empty_sockets(self):
        self.assertEqual(practice.summarize_socket_states([]), {"counts": {}, "congested": 0})


class FindHotFrames(unittest.TestCase):
    def test_ranking_tie_break_and_blank_filtering(self):
        samples = [
            "main;serve;crc",
            "main;serve;crc;",
            "  ",
            "main;serve;zlib",
            "main;serve;json",
            " ; ",
        ]
        self.assertEqual(
            practice.find_hot_frames(samples, 2),
            [("crc", 50.0), ("json", 25.0)],
        )
        self.assertEqual(
            practice.find_hot_frames(samples, 5),
            [("crc", 50.0), ("json", 25.0), ("zlib", 25.0)],
        )

    def test_empty_samples(self):
        self.assertEqual(practice.find_hot_frames([], 3), [])
        self.assertEqual(practice.find_hot_frames(["", " ; "], 2), [])

    def test_invalid_top_k_raises_value_error(self):
        with self.assertRaises(ValueError):
            practice.find_hot_frames(["main;a"], 0)
        with self.assertRaises(ValueError):
            practice.find_hot_frames(["main;a"], -1)


if __name__ == "__main__":
    unittest.main()
