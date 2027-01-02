import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RoundRobinSchedule(unittest.TestCase):
    def test_preemption_order(self):
        self.assertEqual(
            practice.round_robin_schedule([("A", 5), ("B", 2)], 2),
            [("B", 4), ("A", 7)],
        )

    def test_partial_final_quantum(self):
        self.assertEqual(
            practice.round_robin_schedule([("A", 2), ("B", 4), ("C", 1)], 3),
            [("A", 2), ("C", 6), ("B", 7)],
        )

    def test_large_quantum_matches_fifo(self):
        self.assertEqual(
            practice.round_robin_schedule([("A", 3), ("B", 4)], 10),
            [("A", 3), ("B", 7)],
        )

    def test_empty_and_invalid_quantum(self):
        self.assertEqual(practice.round_robin_schedule([], 2), [])
        with self.assertRaises(ValueError):
            practice.round_robin_schedule([("A", 2)], 0)
        with self.assertRaises(ValueError):
            practice.round_robin_schedule([], -1)


class AverageTurnaroundSjf(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(practice.average_turnaround_sjf([]), 0.0)

    def test_sorts_shortest_first(self):
        self.assertEqual(
            practice.average_turnaround_sjf([("batch", 9), ("ui", 1), ("api", 2)]),
            5.33,
        )

    def test_convoy_avoided(self):
        self.assertEqual(
            practice.average_turnaround_sjf([("long", 10), ("s1", 2), ("s2", 4)]),
            8.0,
        )

    def test_single_job(self):
        self.assertEqual(practice.average_turnaround_sjf([("only", 7)]), 7.0)


class CountPageFaults(unittest.TestCase):
    def test_beladys_anomaly_fifo(self):
        seq = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
        self.assertEqual(practice.count_page_faults(seq, 3, "fifo"), 9)
        self.assertEqual(practice.count_page_faults(seq, 4, "fifo"), 10)

    def test_lru_refreshes_on_hit(self):
        self.assertEqual(practice.count_page_faults([1, 2, 1, 3, 1], 2, "lru"), 3)
        self.assertEqual(practice.count_page_faults([1, 2, 1, 3, 1, 2, 3, 1], 2, "lru"), 6)

    def test_opt_lower_bound(self):
        seq = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
        self.assertEqual(practice.count_page_faults(seq, 3, "opt"), 7)
        self.assertEqual(practice.count_page_faults(seq, 4, "opt"), 6)

    def test_empty_and_validation(self):
        self.assertEqual(practice.count_page_faults([], 2, "fifo"), 0)
        with self.assertRaises(ValueError):
            practice.count_page_faults([1, 2], 0, "lru")
        with self.assertRaises(ValueError):
            practice.count_page_faults([1, 2], 2, "random")


if __name__ == "__main__":
    unittest.main()
