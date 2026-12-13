import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ParsePyvenvCfg(unittest.TestCase):
    def test_standard_cfg(self):
        text = "home = /opt/py/bin\ninclude-system-site-packages = false\nversion = 3.13.2\n"
        self.assertEqual(
            practice.parse_pyvenv_cfg(text),
            {
                "home": "/opt/py/bin",
                "include-system-site-packages": "false",
                "version": "3.13.2",
            },
        )

    def test_blank_lines(self):
        self.assertEqual(practice.parse_pyvenv_cfg("\n  prompt = demo \n\n"), {"prompt": "demo"})


class FindConflicts(unittest.TestCase):
    def test_single_conflict(self):
        a = {"requests": "2.28", "pytest": "8.0"}
        b = {"requests": "2.32", "pytest": "8.0", "flask": "3.0"}
        self.assertEqual(practice.find_conflicts(a, b), ["requests"])

    def test_multiple_sorted(self):
        a = {"z": "1", "a": "1", "m": "2"}
        b = {"z": "2", "a": "3", "m": "2"}
        self.assertEqual(practice.find_conflicts(a, b), ["a", "z"])

    def test_no_conflict(self):
        self.assertEqual(practice.find_conflicts({"a": "1"}, {"b": "2"}), [])


if __name__ == "__main__":
    unittest.main()
