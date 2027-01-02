import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class SimulateClockReplacer(unittest.TestCase):
    def test_empty_or_non_positive_capacity(self):
        self.assertEqual(practice.simulate_clock_replacer(0, [1, 2, 3]), [])
        self.assertEqual(practice.simulate_clock_replacer(-2, [1, 2]), [])

    def test_no_evictions_when_fits(self):
        self.assertEqual(practice.simulate_clock_replacer(3, [1, 2, 3, 1, 2]), [])

    def test_second_chance_eviction_order(self):
        self.assertEqual(practice.simulate_clock_replacer(3, [1, 2, 3, 4, 2, 5]), [1, 3])

    def test_hit_does_not_advance_hand(self):
        self.assertEqual(practice.simulate_clock_replacer(2, [1, 2, 1, 3, 4]), [1, 2])

    def test_single_frame_capacity(self):
        self.assertEqual(practice.simulate_clock_replacer(1, [10, 10, 20, 30, 30]), [10, 20])


class PackSlottedPage(unittest.TestCase):
    def test_empty_records(self):
        self.assertEqual(practice.pack_slotted_page(64, []), [])

    def test_exact_single_page_fit(self):
        self.assertEqual(
            practice.pack_slotted_page(40, [28], header_size=8, slot_size=4),
            [{"count": 1, "free_bytes": 0}],
        )

    def test_sequential_split_across_pages(self):
        self.assertEqual(
            practice.pack_slotted_page(40, [10, 8, 12], header_size=8, slot_size=4),
            [{"count": 2, "free_bytes": 6}, {"count": 1, "free_bytes": 16}],
        )

    def test_custom_header_and_slot_sizes(self):
        self.assertEqual(
            practice.pack_slotted_page(50, [10, 10, 10], header_size=10, slot_size=6),
            [{"count": 2, "free_bytes": 8}, {"count": 1, "free_bytes": 24}],
        )

    def test_record_too_large_raises(self):
        with self.assertRaises(ValueError):
            practice.pack_slotted_page(40, [29], header_size=8, slot_size=4)
        with self.assertRaises(ValueError):
            practice.pack_slotted_page(10, [1], header_size=8, slot_size=4)


class LruKEvict(unittest.TestCase):
    def test_zero_capacity_and_invalid_k(self):
        self.assertEqual(practice.lru_k_evict([("A", 1)], 0, 2), [])
        with self.assertRaises(ValueError):
            practice.lru_k_evict([("A", 1)], 2, 0)

    def test_cold_scan_evicted_before_hot_pages(self):
        log = [
            ("IDX", 1),
            ("IDX", 2),
            ("HOT", 3),
            ("HOT", 4),
            ("S1", 5),
            ("S2", 6),
            ("S3", 7),
        ]
        self.assertEqual(practice.lru_k_evict(log, 3, 1), ["IDX", "HOT"])
        self.assertEqual(practice.lru_k_evict(log, 3, 2), ["S1", "S2"])

    def test_tie_break_inf_by_oldest_first_access(self):
        log = [("A", 1), ("B", 2), ("C", 3), ("D", 4)]
        self.assertEqual(practice.lru_k_evict(log, 3, 2), ["A"])

    def test_finite_distance_uses_kth_most_recent(self):
        log = [("P", 1), ("P", 10), ("Q", 3), ("Q", 4), ("R", 11)]
        self.assertEqual(practice.lru_k_evict(log, 2, 2), ["P"])

    def test_re_access_after_eviction_keeps_history(self):
        log = [("A", 1), ("B", 2), ("C", 3), ("A", 4), ("D", 5)]
        self.assertEqual(practice.lru_k_evict(log, 2, 2), ["A", "B", "C"])


if __name__ == "__main__":
    unittest.main()
