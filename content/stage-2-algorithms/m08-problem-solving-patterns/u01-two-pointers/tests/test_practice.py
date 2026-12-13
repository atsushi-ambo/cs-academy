import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class TwoSumSorted(unittest.TestCase):
    def test_found(self):
        self.assertEqual(practice.two_sum_sorted([1, 3, 5, 8, 12], 13), (0, 4))
        self.assertEqual(practice.two_sum_sorted([2, 4, 6, 9, 15], 13), (1, 3))
        self.assertEqual(practice.two_sum_sorted([-5, -2, 0, 3, 7], 5), (1, 4))

    def test_not_found(self):
        self.assertIsNone(practice.two_sum_sorted([1, 2, 3], 10))
        self.assertIsNone(practice.two_sum_sorted([], 0))
        self.assertIsNone(practice.two_sum_sorted([5], 10))


class DedupSorted(unittest.TestCase):
    def test_basic(self):
        original = [1, 1, 2, 2, 2, 3, 5, 5]
        self.assertEqual(practice.dedup_sorted(original), [1, 2, 3, 5])
        self.assertEqual(original, [1, 1, 2, 2, 2, 3, 5, 5])

    def test_edges(self):
        self.assertEqual(practice.dedup_sorted([]), [])
        self.assertEqual(practice.dedup_sorted([7]), [7])
        self.assertEqual(practice.dedup_sorted([4, 4, 4]), [4])


class MaxWaterArea(unittest.TestCase):
    def test_classic(self):
        self.assertEqual(practice.max_water_area([1, 8, 6, 2, 5, 4, 8, 3, 7]), 49)
        self.assertEqual(practice.max_water_area([1, 1]), 1)

    def test_edges(self):
        self.assertEqual(practice.max_water_area([]), 0)
        self.assertEqual(practice.max_water_area([5]), 0)
        self.assertEqual(practice.max_water_area([4, 3, 2, 1, 4]), 16)
