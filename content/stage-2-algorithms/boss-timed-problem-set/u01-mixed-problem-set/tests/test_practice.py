import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class TwoSumClosest(unittest.TestCase):
    def test_basic_and_tie(self):
        self.assertEqual(practice.two_sum_closest([-4, -1, 2, 5, 8], 6), 7)
        self.assertEqual(practice.two_sum_closest([1, 2, 4, 6], 6), 6)
        self.assertEqual(practice.two_sum_closest([1, 3, 5], 5), 4)

    def test_short(self):
        self.assertIsNone(practice.two_sum_closest([], 5))
        self.assertIsNone(practice.two_sum_closest([10], 5))


class MaxKDistinctLen(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(practice.max_k_distinct_len("eceba", 2), 3)
        self.assertEqual(practice.max_k_distinct_len("aaabbccd", 2), 5)

    def test_edges(self):
        self.assertEqual(practice.max_k_distinct_len("abc", 0), 0)
        self.assertEqual(practice.max_k_distinct_len("", 3), 0)
        self.assertEqual(practice.max_k_distinct_len("aaaa", 1), 4)


class LongestZeroSumSubarray(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(practice.longest_zero_sum_subarray([4, -2, -2, 3, -3]), 5)
        self.assertEqual(practice.longest_zero_sum_subarray([1, 2, -2, 4, -4]), 4)

    def test_edges(self):
        self.assertEqual(practice.longest_zero_sum_subarray([1, 2, 3]), 0)
        self.assertEqual(practice.longest_zero_sum_subarray([0]), 1)
        self.assertEqual(practice.longest_zero_sum_subarray([]), 0)


class NextSmallerDistances(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(practice.next_smaller_distances([6, 4, 5, 2, 3]), [1, 2, 1, 0, 0])
        self.assertEqual(practice.next_smaller_distances([1, 2, 3, 4]), [0, 0, 0, 0])

    def test_duplicates_and_empty(self):
        self.assertEqual(practice.next_smaller_distances([5, 5, 3]), [2, 1, 0])
        self.assertEqual(practice.next_smaller_distances([]), [])


class MinArrowsToBurst(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(practice.min_arrows_to_burst([[10, 16], [2, 8], [1, 6], [7, 12]]), 2)
        self.assertEqual(practice.min_arrows_to_burst([[1, 2], [3, 4], [5, 6]]), 3)

    def test_touching_and_empty(self):
        self.assertEqual(practice.min_arrows_to_burst([[1, 2], [2, 3], [3, 4]]), 2)
        self.assertEqual(practice.min_arrows_to_burst([]), 0)
