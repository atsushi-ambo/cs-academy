import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class WithLabel(unittest.TestCase):
    def test_empty(self):
        labels = []
        self.assertEqual(practice.with_label(labels, "db"), ["db"])
        self.assertEqual(labels, [])

    def test_duplicate_in_new_list(self):
        labels = ["db"]
        result = practice.with_label(labels, "db")
        self.assertEqual(result, ["db", "db"])
        self.assertEqual(labels, ["db"])
        self.assertIsNot(result, labels)

    def test_order(self):
        self.assertEqual(practice.with_label(["a", "b", "a"], "c"), ["a", "b", "a", "c"])


class CollectLabel(unittest.TestCase):
    def test_fresh_defaults(self):
        first = practice.collect_label("db")
        second = practice.collect_label("api")
        self.assertEqual(first, ["db"])
        self.assertEqual(second, ["api"])
        self.assertIsNot(first, second)

    def test_explicit_none(self):
        self.assertEqual(practice.collect_label("db", None), ["db"])

    def test_explicit_list_keeps_identity(self):
        labels = []
        self.assertIs(practice.collect_label("db", labels), labels)
        self.assertIs(practice.collect_label("db", labels), labels)
        self.assertEqual(labels, ["db", "db"])


class CountLabel(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(practice.count_label([], "db"), 0)

    def test_single_miss(self):
        self.assertEqual(practice.count_label(["db"], "api"), 0)

    def test_other_label_matches(self):
        self.assertEqual(practice.count_label(["api", "db", "api"], "api"), 2)

    def test_duplicates_and_repeat(self):
        labels = ["db", "api", "db"]
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(practice.count_label(labels, "db"), 2)
            self.assertEqual(practice.count_label(labels, "db"), 2)
        self.assertEqual(output.getvalue(), "")
        self.assertEqual(labels, ["db", "api", "db"])


if __name__ == "__main__":
    unittest.main()
