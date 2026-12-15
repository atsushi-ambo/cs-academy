import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RangeSums(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(
            practice.range_sums([3, 1, 4, 1, 5], [(0, 2), (1, 4), (2, 2), (0, 4)]),
            [8, 11, 4, 14],
        )

    def test_negatives_and_empty_queries(self):
        self.assertEqual(practice.range_sums([-2, 5, -3, 7], [(0, 3), (1, 2)]), [7, 2])
        self.assertEqual(practice.range_sums([1, 2, 3], []), [])


class PivotIndex(unittest.TestCase):
    def test_found(self):
        self.assertEqual(practice.pivot_index([1, 7, 3, 6, 5, 6]), 3)
        self.assertEqual(practice.pivot_index([2, 1, -1]), 0)
        self.assertEqual(practice.pivot_index([-1, 1, 2]), 2)

    def test_not_found(self):
        self.assertEqual(practice.pivot_index([1, 2, 3]), -1)
        self.assertEqual(practice.pivot_index([]), -1)


class CountSubarraysWithSum(unittest.TestCase):
    def test_positive(self):
        self.assertEqual(practice.count_subarrays_with_sum([1, 2, 1, 2], 3), 3)
        self.assertEqual(practice.count_subarrays_with_sum([1, 1, 1], 2), 2)

    def test_negatives_and_zeros(self):
        self.assertEqual(practice.count_subarrays_with_sum([2, -2, 2], 2), 3)
        self.assertEqual(practice.count_subarrays_with_sum([0, 0, 0], 0), 6)
        self.assertEqual(practice.count_subarrays_with_sum([], 0), 0)
