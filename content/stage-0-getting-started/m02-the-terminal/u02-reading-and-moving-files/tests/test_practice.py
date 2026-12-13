import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class MoveFile(unittest.TestCase):
    def test_rename(self):
        original = {"draft.txt": "hello"}
        moved = practice.move_file(original, "draft.txt", "final.txt")
        self.assertEqual(moved, {"final.txt": "hello"})
        self.assertEqual(original, {"draft.txt": "hello"})

    def test_overwrite(self):
        files = {"a.txt": "new", "b.txt": "old"}
        self.assertEqual(practice.move_file(files, "a.txt", "b.txt"), {"b.txt": "new"})

    def test_missing(self):
        self.assertIsNone(practice.move_file({"a.txt": "hi"}, "none.txt", "b.txt"))

    def test_same_name(self):
        self.assertEqual(practice.move_file({"a.txt": "hi"}, "a.txt", "a.txt"), {"a.txt": "hi"})


class PageLines(unittest.TestCase):
    def test_middle_page(self):
        self.assertEqual(practice.page_lines(["a", "b", "c", "d", "e"], 2, 2), ["c", "d"])

    def test_last_partial_page(self):
        self.assertEqual(practice.page_lines(["a", "b", "c", "d", "e"], 3, 2), ["e"])

    def test_past_end(self):
        self.assertEqual(practice.page_lines(["a", "b"], 4, 2), [])


if __name__ == "__main__":
    unittest.main()
