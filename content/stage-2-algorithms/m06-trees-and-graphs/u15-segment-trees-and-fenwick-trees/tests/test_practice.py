import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class FenwickRangeSums(unittest.TestCase):
    def test_basic_queries_and_updates(self):
        vals = [3, 1, 4, 1, 5, 9]
        ops = [
            ("sum", 0, 5),
            ("sum", 2, 4),
            ("add", 3, 10),
            ("sum", 2, 4),
            ("sum", 3, 3),
            ("add", 0, -3),
            ("sum", 0, 1),
        ]
        self.assertEqual(practice.fenwick_range_sums(vals, ops), [23, 10, 20, 11, 1])

    def test_empty_and_single(self):
        self.assertEqual(practice.fenwick_range_sums([], []), [])
        self.assertEqual(
            practice.fenwick_range_sums([7], [("sum", 0, 0), ("add", 0, 5), ("sum", 0, 0)]),
            [7, 12],
        )


class SegmentTreeRangeMin(unittest.TestCase):
    def test_non_power_of_two_and_updates(self):
        vals = [5, 2, 8, 1, 4]
        ops = [
            ("min", 0, 4),
            ("min", 0, 2),
            ("min", 2, 2),
            ("set", 3, 10),
            ("min", 0, 4),
            ("min", 2, 4),
            ("set", 0, -3),
            ("min", 0, 1),
        ]
        self.assertEqual(practice.segment_tree_range_min(vals, ops), [1, 2, 8, 2, 4, -3])

    def test_empty_and_single(self):
        self.assertEqual(practice.segment_tree_range_min([], []), [])
        self.assertEqual(
            practice.segment_tree_range_min([9], [("min", 0, 0), ("set", 0, -2), ("min", 0, 0)]),
            [9, -2],
        )


class CountInversions(unittest.TestCase):
    def test_small_and_duplicates(self):
        self.assertEqual(practice.count_inversions([]), 0)
        self.assertEqual(practice.count_inversions([42]), 0)
        self.assertEqual(practice.count_inversions([1, 2, 3, 4]), 0)
        self.assertEqual(practice.count_inversions([3, 1, 2]), 2)
        self.assertEqual(practice.count_inversions([2, 2, 1, 2]), 2)
        self.assertEqual(practice.count_inversions([5, 4, 3, 2, 1]), 10)

    def test_negative_large_and_scale(self):
        self.assertEqual(practice.count_inversions([10**12, -5, 10**12, 0]), 3)
        rev = list(range(2000, 0, -1))
        self.assertEqual(practice.count_inversions(rev), 2000 * 1999 // 2)


if __name__ == "__main__":
    unittest.main()
