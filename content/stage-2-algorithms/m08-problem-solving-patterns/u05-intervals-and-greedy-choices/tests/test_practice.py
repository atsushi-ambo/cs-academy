import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class MergeIntervals(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(
            practice.merge_intervals([[1, 3], [8, 10], [2, 6], [15, 18]]),
            [[1, 6], [8, 10], [15, 18]],
        )
        self.assertEqual(practice.merge_intervals([[1, 10], [2, 5], [3, 7]]), [[1, 10]])

    def test_touching_and_empty(self):
        self.assertEqual(practice.merge_intervals([[1, 4], [4, 5]]), [[1, 5]])
        self.assertEqual(practice.merge_intervals([]), [])


class MaxNonOverlapping(unittest.TestCase):
    def test_classic(self):
        self.assertEqual(practice.max_non_overlapping([[0, 10], [1, 3], [3, 5], [4, 7], [6, 9]]), 3)
        self.assertEqual(practice.max_non_overlapping([[1, 2], [2, 3], [3, 4], [1, 3]]), 3)

    def test_edges(self):
        self.assertEqual(practice.max_non_overlapping([]), 0)
        self.assertEqual(practice.max_non_overlapping([[1, 5], [1, 5], [1, 5]]), 1)


class MinMeetingRooms(unittest.TestCase):
    def test_classic(self):
        self.assertEqual(practice.min_meeting_rooms([[0, 30], [5, 10], [15, 20]]), 2)
        self.assertEqual(practice.min_meeting_rooms([[7, 10], [2, 4]]), 1)
        self.assertEqual(practice.min_meeting_rooms([[0, 30], [5, 10], [10, 20]]), 2)

    def test_peak_three_and_empty(self):
        self.assertEqual(practice.min_meeting_rooms([[1, 5], [2, 6], [3, 7]]), 3)
        self.assertEqual(practice.min_meeting_rooms([]), 0)
