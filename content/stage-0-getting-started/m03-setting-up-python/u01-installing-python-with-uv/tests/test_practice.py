import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class MeetsMinVersion(unittest.TestCase):
    def test_numeric_minor(self):
        self.assertTrue(practice.meets_min_version("3.13.0", "3.9"))
        self.assertFalse(practice.meets_min_version("3.9.5", "3.13"))

    def test_equal_with_padding(self):
        self.assertTrue(practice.meets_min_version("3.13", "3.13.0"))
        self.assertTrue(practice.meets_min_version("3.13.0", "3.13"))

    def test_patch(self):
        self.assertFalse(practice.meets_min_version("3.13.1", "3.13.2"))
        self.assertTrue(practice.meets_min_version("3.13.10", "3.13.2"))


class SelectPython(unittest.TestCase):
    def test_highest_patch(self):
        versions = ["3.11.8", "3.13.2", "3.13.10", "3.12.5"]
        self.assertEqual(practice.select_python(versions, "3.13"), "3.13.10")

    def test_prefix_boundary(self):
        self.assertIsNone(practice.select_python(["3.13.1"], "3.1"))

    def test_exact(self):
        self.assertEqual(practice.select_python(["3.13.1", "3.13.2"], "3.13.1"), "3.13.1")


if __name__ == "__main__":
    unittest.main()
