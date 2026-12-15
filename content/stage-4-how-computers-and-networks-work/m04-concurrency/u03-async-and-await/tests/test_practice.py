import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class AsyncSquareAll(unittest.TestCase):
    def test_preserves_order(self):
        self.assertEqual(practice.async_square_all([3, -2, 5, 0]), [9, 4, 25, 0])
        self.assertEqual(practice.async_square_all([]), [])


class RunBounded(unittest.TestCase):
    def test_respects_semaphore_limit(self):
        results, peak = practice.run_bounded([1, 2, 3, 4, 5], 2)
        self.assertEqual(results, [2, 4, 6, 8, 10])
        self.assertEqual(peak, 2)

        results2, peak2 = practice.run_bounded([10, 20], 5)
        self.assertEqual(results2, [20, 40])
        self.assertEqual(peak2, 2)

        self.assertEqual(practice.run_bounded([], 2), ([], 0))
