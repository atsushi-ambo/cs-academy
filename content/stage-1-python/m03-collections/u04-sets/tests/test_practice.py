import importlib.util
import os
import pathlib
import unittest

UNIT_DIR = pathlib.Path(__file__).resolve().parent.parent
TARGET = os.environ.get("CS_ACADEMY_TARGET", "exercises")
if TARGET not in {"exercises", "solutions"}:
    raise SystemExit("CS_ACADEMY_TARGET must be 'exercises' or 'solutions'")

_spec = importlib.util.spec_from_file_location(
    "practice", UNIT_DIR / TARGET / "practice.py"
)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


class UniqueCount(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(m.unique_count(["web", "db", "web", "cache"]), 3)

    def test_empty(self):
        self.assertEqual(m.unique_count([]), 0)

    def test_all_same(self):
        self.assertEqual(m.unique_count([5, 5, 5]), 1)

    def test_does_not_mutate_input(self):
        items = ["a", "a", "b"]
        m.unique_count(items)
        self.assertEqual(items, ["a", "a", "b"])


class InventoryDiff(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(
            m.inventory_diff(["web01", "web02", "db01"], ["web01", "db01", "cache01"]),
            {"missing": ["web02"], "extra": ["cache01"]},
        )

    def test_exact_match(self):
        self.assertEqual(
            m.inventory_diff(["web01", "db01"], ["db01", "web01"]),
            {"missing": [], "extra": []},
        )

    def test_empty(self):
        self.assertEqual(m.inventory_diff([], []), {"missing": [], "extra": []})

    def test_duplicates_in_inputs(self):
        self.assertEqual(
            m.inventory_diff(["web01", "web01", "db01"], ["db01", "cache01", "cache01"]),
            {"missing": ["web01"], "extra": ["cache01"]},
        )


class DeduplicateKeepOrder(unittest.TestCase):
    def test_keeps_first_occurrence(self):
        self.assertEqual(
            m.deduplicate_keep_order(["web01", "db01", "web01", "cache01", "db01"]),
            ["web01", "db01", "cache01"],
        )

    def test_empty(self):
        self.assertEqual(m.deduplicate_keep_order([]), [])

    def test_does_not_mutate_input(self):
        items = [3, 1, 3, 2]
        result = m.deduplicate_keep_order(items)
        self.assertEqual(result, [3, 1, 2])
        self.assertEqual(items, [3, 1, 3, 2])
        self.assertIsNot(result, items)


if __name__ == "__main__":
    unittest.main()
