import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class AnchorPath(unittest.TestCase):
    def test_absolute(self):
        self.assertEqual(practice.anchor_path("/team", "/log"), "/log")

    def test_relative(self):
        self.assertEqual(practice.anchor_path("/a/b", "../log"), "/a/b/../log")

    def test_root(self):
        self.assertEqual(practice.anchor_path("/", "run"), "/run")

    def test_dot(self):
        self.assertEqual(practice.anchor_path("/a", "."), "/a/.")


class NormalizePath(unittest.TestCase):
    def test_messy(self):
        self.assertEqual(practice.normalize_path("/ops//old/.././log/"), "/ops/log")

    def test_root(self):
        self.assertEqual(practice.normalize_path("/../../"), "/")

    def test_plain(self):
        self.assertEqual(practice.normalize_path("/ops/log"), "/ops/log")

    def test_hidden(self):
        self.assertEqual(practice.normalize_path("/.ops/..old"), "/.ops/..old")


class OpenFrom(unittest.TestCase):
    def test_folder(self):
        self.assertEqual(practice.open_from({"/a/log": "a", "/b/log": "b"}, "/b", "log"), "b")

    def test_root_and_unchanged(self):
        files = {"/notice": ""}
        self.assertEqual(practice.open_from(files, "/", "notice"), "")
        self.assertEqual(files, {"/notice": ""})

    def test_missing(self):
        self.assertIsNone(practice.open_from({}, "/ops", "log"))



if __name__ == "__main__":
    unittest.main()
