import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class MergeValue(unittest.TestCase):
    def test_one_side_each(self):
        self.assertEqual(practice.merge_value("20", "20", "45"), ("clean", "45"))
        self.assertEqual(practice.merge_value("20", "30", "20"), ("clean", "30"))

    def test_agree(self):
        self.assertEqual(practice.merge_value(None, "", ""), ("clean", ""))

    def test_clean_delete(self):
        self.assertEqual(practice.merge_value("20", None, "20"), ("clean", None))

    def test_edit_and_delete(self):
        self.assertEqual(practice.merge_value("20", "30", None), ("conflict", None))

    def test_different_adds(self):
        self.assertEqual(practice.merge_value(None, "west", "east"), ("conflict", None))


class ConflictingPaths(unittest.TestCase):
    def test_order_and_deletion(self):
        paths = ["z", "both", "a", "one"]
        base = {"z": "old", "both": "x", "a": "A", "one": "old"}
        current = {"a": "B", "one": "new"}
        incoming = {"z": "", "a": "C", "one": "old"}
        self.assertEqual(practice.conflicting_paths(paths, base, current, incoming), ["z", "a"])
        self.assertEqual(paths, ["z", "both", "a", "one"])
        self.assertEqual(base, {"z": "old", "both": "x", "a": "A", "one": "old"})
        self.assertEqual(current, {"a": "B", "one": "new"})
        self.assertEqual(incoming, {"z": "", "a": "C", "one": "old"})

    def test_both_added_same(self):
        self.assertEqual(practice.conflicting_paths(["x"], {}, {"x": "ok"}, {"x": "ok"}), [])

    def test_empty_model(self):
        self.assertEqual(practice.conflicting_paths([], {}, {}, {}), [])

    def test_both_added_different(self):
        self.assertEqual(practice.conflicting_paths(["z"], {}, {"z": ""}, {"z": "on"}), ["z"])


class ApplyResolutions(unittest.TestCase):
    def test_delete_and_create_blank(self):
        clean = {"a": "old", "outside": "keep"}
        conflicts = ["a", "b", "c"]
        choices = {"a": None, "b": "", "c": None, "outside": "skip"}
        self.assertEqual(practice.apply_resolutions(clean, conflicts, choices), {"b": "", "outside": "keep"})
        self.assertEqual(clean, {"a": "old", "outside": "keep"})
        self.assertEqual(conflicts, ["a", "b", "c"])
        self.assertEqual(choices, {"a": None, "b": "", "c": None, "outside": "skip"})

    def test_missing_after_valid(self):
        clean = {"a": "old"}
        self.assertIsNone(practice.apply_resolutions(clean, ["a", "b"], {"a": "new"}))
        self.assertEqual(clean, {"a": "old"})

    def test_no_conflicts(self):
        self.assertEqual(practice.apply_resolutions({"owner": "ops"}, [], {"owner": "ignored"}), {"owner": "ops"})

    def test_replace_existing(self):
        self.assertEqual(practice.apply_resolutions({"a": "old"}, ["a"], {"a": "new"}), {"a": "new"})



if __name__ == "__main__":
    unittest.main()
