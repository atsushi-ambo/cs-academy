import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class NextGreaterElements(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(practice.next_greater_elements([2, 1, 5, 3, 4]), [5, 5, -1, 4, -1])
        self.assertEqual(practice.next_greater_elements([4, 3, 2, 1]), [-1, -1, -1, -1])

    def test_duplicates_and_empty(self):
        self.assertEqual(practice.next_greater_elements([3, 3, 4]), [4, 4, -1])
        self.assertEqual(practice.next_greater_elements([]), [])


class DailyTemperatures(unittest.TestCase):
    def test_classic(self):
        self.assertEqual(
            practice.daily_temperatures([73, 74, 75, 71, 69, 72, 76, 73]),
            [1, 1, 4, 2, 1, 1, 0, 0],
        )
        self.assertEqual(practice.daily_temperatures([70, 70, 75]), [2, 1, 0])

    def test_edges(self):
        self.assertEqual(practice.daily_temperatures([]), [])
        self.assertEqual(practice.daily_temperatures([90, 80, 70]), [0, 0, 0])


class LargestRectangleArea(unittest.TestCase):
    def test_classic(self):
        self.assertEqual(practice.largest_rectangle_area([2, 1, 5, 6, 2, 3]), 10)
        self.assertEqual(practice.largest_rectangle_area([2, 4]), 4)

    def test_edges(self):
        self.assertEqual(practice.largest_rectangle_area([]), 0)
        self.assertEqual(practice.largest_rectangle_area([5]), 5)
        self.assertEqual(practice.largest_rectangle_area([3, 3, 3, 3]), 12)
