import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class IsAncestor(unittest.TestCase):
    def test_second_parent(self):
        self.assertIs(practice.is_ancestor({"M": ["B", "C"], "B": ["A"], "C": ["A"], "A": []}, "C", "M"), True)

    def test_same(self):
        self.assertIs(practice.is_ancestor({"A": []}, "A", "A"), True)

    def test_no_reverse_link(self):
        self.assertIs(practice.is_ancestor({"A": [], "B": ["A"]}, "B", "A"), False)

    def test_many_paths_finish(self):
        parents = {"a0": [], "b0": []}
        for i in range(1, 40):
            parents["a%d" % i] = ["a%d" % (i - 1), "b%d" % (i - 1)]
            parents["b%d" % i] = ["a%d" % (i - 1), "b%d" % (i - 1)]
        self.assertIs(practice.is_ancestor(parents, "none", "a39"), False)

    def test_missing_and_shared(self):
        parents = {"M": ["B", "C"], "B": ["A"], "C": ["A"], "A": []}
        self.assertIs(practice.is_ancestor(parents, "Z", "M"), False)
        self.assertEqual(parents, {"M": ["B", "C"], "B": ["A"], "C": ["A"], "A": []})


class MergeKind(unittest.TestCase):
    def test_same(self):
        self.assertEqual(practice.merge_kind("A", "A", ["A"], ["A"]), "up-to-date")

    def test_behind(self):
        self.assertEqual(practice.merge_kind("B", "A", ["B", "A"], ["A"]), "up-to-date")

    def test_ahead(self):
        self.assertEqual(practice.merge_kind("A", "C", ["A"], ["C", "B", "A"]), "fast-forward")

    def test_split(self):
        left = ["B", "A"]
        right = ["C", "A"]
        self.assertEqual(practice.merge_kind("B", "C", left, right), "three-way")
        self.assertEqual(left, ["B", "A"])
        self.assertEqual(right, ["C", "A"])


class RecordMerge(unittest.TestCase):
    def test_parent_order(self):
        parents = {"A": [], "B": ["A"], "C": ["A"]}
        tips = {"main": "B", "fix": "C", "other": "A"}
        actual = practice.record_merge(parents, tips, "main", "fix", "M")
        self.assertEqual(actual, ({"A": [], "B": ["A"], "C": ["A"], "M": ["B", "C"]},
                                  {"main": "M", "fix": "C", "other": "A"}))
        self.assertEqual(parents, {"A": [], "B": ["A"], "C": ["A"]})
        self.assertEqual(tips, {"main": "B", "fix": "C", "other": "A"})

    def test_reverse_direction(self):
        actual = practice.record_merge({"X": [], "Y": []}, {"west": "X", "east": "Y"}, "east", "west", "join")
        self.assertEqual(actual, ({"X": [], "Y": [], "join": ["Y", "X"]}, {"west": "X", "east": "join"}))



if __name__ == "__main__":
    unittest.main()
