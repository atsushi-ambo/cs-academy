import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RowsToColumns(unittest.TestCase):
    def test_transposes_and_fills_missing_with_none(self):
        rows = [{"a": 1, "b": 10}, {"a": 2}]
        self.assertEqual(
            practice.rows_to_columns(rows, ["a", "b"]),
            {"a": [1, 2], "b": [10, None]},
        )

    def test_empty_rows_keeps_empty_lists(self):
        self.assertEqual(practice.rows_to_columns([], ["x", "y"]), {"x": [], "y": []})


class RleEncode(unittest.TestCase):
    def test_encodes_consecutive_runs(self):
        self.assertEqual(
            practice.rle_encode(["JP", "JP", "US", "JP"]),
            [("JP", 2), ("US", 1), ("JP", 1)],
        )

    def test_empty_list(self):
        self.assertEqual(practice.rle_encode([]), [])

    def test_single_run(self):
        self.assertEqual(practice.rle_encode([7, 7, 7]), [(7, 3)])


class ColumnarFilterSum(unittest.TestCase):
    def test_sums_matching_rows_only(self):
        cols = {
            "country": ["US", "JP", "JP", "DE"],
            "amount": [100, 250, 150, 90],
            "unused": ["a", "b", "c", "d"],
        }
        self.assertEqual(practice.columnar_filter_sum(cols, "country", "JP", "amount"), 400)

    def test_no_matches_returns_zero(self):
        cols = {"country": ["US"], "amount": [100]}
        self.assertEqual(practice.columnar_filter_sum(cols, "country", "FR", "amount"), 0)

    def test_empty_columns_returns_zero(self):
        cols = {"country": [], "amount": []}
        self.assertEqual(practice.columnar_filter_sum(cols, "country", "JP", "amount"), 0)
