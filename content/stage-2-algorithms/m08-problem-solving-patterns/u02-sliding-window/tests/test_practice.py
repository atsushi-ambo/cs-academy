import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class MaxWindowSum(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(practice.max_window_sum([2, 1, 5, 1, 3, 2], 3), 9)
        self.assertEqual(practice.max_window_sum([-4, -1, -7, -2], 2), -5)

    def test_invalid_k(self):
        self.assertIsNone(practice.max_window_sum([1, 2], 3))
        self.assertIsNone(practice.max_window_sum([1, 2], 0))
        self.assertIsNone(practice.max_window_sum([], 1))


class LongestUniqueSubstring(unittest.TestCase):
    def test_classic(self):
        self.assertEqual(practice.longest_unique_substring("abcabcbb"), 3)
        self.assertEqual(practice.longest_unique_substring("bbbbb"), 1)
        self.assertEqual(practice.longest_unique_substring("pwwkew"), 3)
        self.assertEqual(practice.longest_unique_substring("abba"), 2)

    def test_edges(self):
        self.assertEqual(practice.longest_unique_substring(""), 0)
        self.assertEqual(practice.longest_unique_substring("abcdef"), 6)


class MinSubarrayLen(unittest.TestCase):
    def test_classic(self):
        self.assertEqual(practice.min_subarray_len(7, [2, 3, 1, 2, 4, 3]), 2)
        self.assertEqual(practice.min_subarray_len(4, [1, 4, 4]), 1)

    def test_not_found(self):
        self.assertEqual(practice.min_subarray_len(11, [1, 1, 1, 1, 1]), 0)
        self.assertEqual(practice.min_subarray_len(5, []), 0)
