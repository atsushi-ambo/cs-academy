import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ParseSignature(unittest.TestCase):
    def test_required_and_optional(self):
        self.assertEqual(
            practice.parse_signature("dict.get(key, default=None)"),
            {"name": "dict.get", "required": ["key"], "optional": ["default"]},
        )

    def test_all_optional(self):
        self.assertEqual(
            practice.parse_signature("str.split(sep=None, maxsplit=-1)"),
            {"name": "str.split", "required": [], "optional": ["sep", "maxsplit"]},
        )

    def test_no_params(self):
        self.assertEqual(
            practice.parse_signature("list.clear()"),
            {"name": "list.clear", "required": [], "optional": []},
        )


class FeatureStatus(unittest.TestCase):
    def test_available(self):
        self.assertEqual(practice.feature_status("3.9", None, "3.13"), "available")
        self.assertEqual(practice.feature_status("3.9", "3.14", "3.13"), "available")

    def test_too_old(self):
        self.assertEqual(practice.feature_status("3.11", None, "3.9"), "too_old")

    def test_deprecated(self):
        self.assertEqual(practice.feature_status("3.6", "3.12", "3.13"), "deprecated")


if __name__ == "__main__":
    unittest.main()
