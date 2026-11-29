import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class KeepLines(unittest.TestCase):
    def test_order_and_spaces(self):
        self.assertEqual(practice.keep_lines("WARN x\nOK\n WARN y \n", "WARN"), "WARN x\n WARN y \n")

    def test_no_final_break(self):
        self.assertEqual(practice.keep_lines("warn x\nWARN y", "WARN"), "WARN y")

    def test_blank_input(self):
        self.assertEqual(practice.keep_lines("", "x"), "")

    def test_no_match(self):
        self.assertEqual(practice.keep_lines("x\ny\n", "z"), "")


class RedirectOutput(unittest.TestCase):
    def test_append(self):
        self.assertEqual(practice.redirect_output({"r": "A"}, "r", "B", ">>"), {"r": "AB"})

    def test_replace_with_empty(self):
        files = {"r": "A", "other": "stay"}
        self.assertEqual(practice.redirect_output(files, "r", "", ">"), {"r": "", "other": "stay"})
        self.assertEqual(files, {"r": "A", "other": "stay"})

    def test_create(self):
        self.assertEqual(practice.redirect_output({}, "r", "B", ">>"), {"r": "B"})


class WarningCount(unittest.TestCase):
    def test_mixed(self):
        self.assertEqual(practice.warning_count("WARN a\nOK\nWARN b", "WARN"), 1)

    def test_empty(self):
        self.assertEqual(practice.warning_count("", "WARN"), 0)

    def test_multiple_matches_on_one_line(self):
        self.assertEqual(practice.warning_count("xy xy\nxy\nXY\n", "xy"), 2)

    def test_only_unterminated_line(self):
        self.assertEqual(practice.warning_count("WARN", "WARN"), 0)



if __name__ == "__main__":
    unittest.main()
