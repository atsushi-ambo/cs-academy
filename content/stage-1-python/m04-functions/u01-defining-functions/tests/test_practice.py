import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class TotalMinutes(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(practice.total_minutes([]), 0)

    def test_one_outage(self):
        self.assertEqual(practice.total_minutes([17]), 17)

    def test_duplicates_and_input(self):
        outages = [4, 4, 1]
        self.assertEqual(practice.total_minutes(outages), 9)
        self.assertEqual(outages, [4, 4, 1])


class SplitMinutes(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(practice.split_minutes(0), (0, 0))

    def test_exact_hour(self):
        self.assertEqual(practice.split_minutes(60), (1, 0))

    def test_leftover(self):
        self.assertEqual(practice.split_minutes(125), (2, 5))


class FirstOver(unittest.TestCase):
    def test_empty(self):
        self.assertIsNone(practice.first_over([], 3))

    def test_equal_is_not_over(self):
        self.assertIsNone(practice.first_over([3], 3))

    def test_first_of_several_and_input(self):
        delays = [2, 5, 5, 9]
        self.assertEqual(practice.first_over(delays, 3), 5)
        self.assertEqual(delays, [2, 5, 5, 9])


if __name__ == "__main__":
    unittest.main()
