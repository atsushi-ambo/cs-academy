import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class CountStatements(unittest.TestCase):
    def test_mixed(self):
        src = "# header\n\nx = 1\n  # indented comment\nprint(x)\n"
        self.assertEqual(practice.count_statements(src), 2)

    def test_empty(self):
        self.assertEqual(practice.count_statements("   \n# only comment\n"), 0)

    def test_single(self):
        self.assertEqual(practice.count_statements("return 0"), 1)


class RunMiniProgram(unittest.TestCase):
    def test_basic_sequence(self):
        lines = ["SET score 10", "ADD score 5", "PRINT score"]
        self.assertEqual(practice.run_mini_program(lines), ["15"])

    def test_comments_and_multiple_vars(self):
        lines = [
            "# start",
            "",
            "SET a 4",
            "SET b 7",
            "PRINT a",
            "ADD b -2",
            "PRINT b",
        ]
        self.assertEqual(practice.run_mini_program(lines), ["4", "5"])

    def test_no_print(self):
        self.assertEqual(practice.run_mini_program(["SET x 1"]), [])


if __name__ == "__main__":
    unittest.main()
