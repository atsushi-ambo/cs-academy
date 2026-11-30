import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class PendingVersions(unittest.TestCase):
    def test_empty_and_non_numeric_order(self):
        ordered = [2, 8, 5]
        result = practice.pending_versions(ordered, [])
        self.assertEqual(result, [2, 8, 5])
        result.append(100)
        self.assertEqual(ordered, [2, 8, 5])
        history = [2]
        self.assertEqual(practice.pending_versions(ordered, history), [8, 5])
        self.assertEqual(history, [2])
        self.assertEqual(practice.pending_versions(ordered, ordered), [])
        self.assertEqual(practice.pending_versions([], []), [])

    def test_gap_and_extra_versions(self):
        for history in ([8], [2, 5], [2, 2], [2, 8, 5, 100]):
            with self.subTest(history=history):
                with self.assertRaises(ValueError):
                    practice.pending_versions([2, 8, 5], history)


class BackfillRows(unittest.TestCase):
    def test_mixed_rows_and_order(self):
        rows = [{"id": "z"}, {"id": "a", "zone": ""}, {"id": "b", "zone": "east"}]
        filled = practice.backfill_rows(rows, "zone", "unknown")
        self.assertEqual(filled, [{"id": "z", "zone": "unknown"},
                                  {"id": "a", "zone": ""}, {"id": "b", "zone": "east"}])
        filled[2]["zone"] = "west"
        self.assertEqual(rows, [{"id": "z"}, {"id": "a", "zone": ""}, {"id": "b", "zone": "east"}])

    def test_empty_and_individual_copies(self):
        rows = []
        self.assertEqual(practice.backfill_rows(rows, "team", "ops"), [])
        row = {"id": "t", "team": "app"}
        filled = practice.backfill_rows([row, row], "team", "ops")
        filled[0]["team"] = "data"
        self.assertEqual(filled[1], {"id": "t", "team": "app"})
        self.assertEqual(row, {"id": "t", "team": "app"})


class SeedMissing(unittest.TestCase):
    def test_existing_first_wins_and_retry(self):
        rows = {"a": "", "c": "Custom"}
        seeds = [("a", "Demo"), ("b", "First"), ("b", "Second"), ("c", "Other")]
        self.assertEqual(practice.seed_missing(rows, seeds), 1)
        self.assertEqual(rows, {"a": "", "b": "First", "c": "Custom"})
        self.assertEqual(practice.seed_missing(rows, seeds), 0)
        self.assertEqual(seeds, [("a", "Demo"), ("b", "First"), ("b", "Second"), ("c", "Other")])

    def test_empty_and_new_ids(self):
        rows = {}
        self.assertEqual(practice.seed_missing(rows, []), 0)
        self.assertEqual(practice.seed_missing(rows, [("z", "last"), ("a", "first")]), 2)
        self.assertEqual(rows, {"z": "last", "a": "first"})


if __name__ == "__main__":
    unittest.main()
