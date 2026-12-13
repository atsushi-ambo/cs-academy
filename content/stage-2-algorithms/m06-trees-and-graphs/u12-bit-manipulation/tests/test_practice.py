import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class SingleNumber(unittest.TestCase):
    def test_single_and_negative(self):
        self.assertEqual(practice.single_number([7]), 7)
        nums = [4, -1, 2, -1, 2, 4, -9]
        orig = list(nums)
        self.assertEqual(practice.single_number(nums), -9)
        self.assertEqual(nums, orig)


class CountSetBits(unittest.TestCase):
    def test_zero_powers_and_mixed(self):
        self.assertEqual(practice.count_set_bits(0), 0)
        self.assertEqual(practice.count_set_bits(1), 1)
        self.assertEqual(practice.count_set_bits(29), 4)
        self.assertEqual(practice.count_set_bits((1 << 20) - 1), 20)


class SubsetsWithSum(unittest.TestCase):
    def test_empty_and_zero_target(self):
        self.assertEqual(practice.subsets_with_sum([], 0), 1)
        self.assertEqual(practice.subsets_with_sum([], 1), 0)

    def test_multiple_matches(self):
        nums = [1, 2, 3, -1]
        orig = list(nums)
        self.assertEqual(practice.subsets_with_sum(nums, 2), 3)
        self.assertEqual(nums, orig)
