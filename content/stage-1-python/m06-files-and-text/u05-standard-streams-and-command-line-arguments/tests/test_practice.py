import sys
import unittest
from io import StringIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class StreamingInput(StringIO):
    def read(self, size=-1):
        if size is None or size < 0:
            raise AssertionError("Read stdin in bounded chunks or one line at a time.")
        return super().read(size)

    def readlines(self, hint=-1):
        if hint is None or hint <= 0:
            raise AssertionError("Do not read all lines at once.")
        return super().readlines(hint)

    def getvalue(self):
        raise AssertionError("Do not take the whole stdin buffer.")


class CountLines(unittest.TestCase):
    def test_empty_and_one(self):
        self.assertEqual(practice.count_lines(StreamingInput(""), ""), 0)
        self.assertEqual(practice.count_lines(StreamingInput("ERR disk"), "ERR "), 1)

    def test_exact_prefix_duplicates_and_blank(self):
        text = "ERR disk\nERROR disk\n\nerr disk\nERR disk"
        self.assertEqual(practice.count_lines(StreamingInput(text), "ERR "), 2)
        self.assertEqual(practice.count_lines(StreamingInput(text), ""), 5)


class ParseLabelArgs(unittest.TestCase):
    def test_default_and_spaces(self):
        self.assertEqual(practice.parse_label_args(["disk alerts"]), ("disk alerts", 1))

    def test_explicit_zero_and_preserve_input(self):
        argv = ["--repeat", "0", "disk"]
        self.assertEqual(practice.parse_label_args(argv), ("disk", 0))
        self.assertEqual(argv, ["--repeat", "0", "disk"])

    def test_option_after_label(self):
        argv = ["disk alerts", "--repeat", "2"]
        self.assertEqual(practice.parse_label_args(argv), ("disk alerts", 2))
        self.assertEqual(argv, ["disk alerts", "--repeat", "2"])


class Main(unittest.TestCase):
    def check_command(self, argv, text, code, result, message):
        source = StreamingInput(text)
        out = StringIO()
        err = StringIO()
        original = argv.copy()
        self.assertEqual(practice.main(argv, source, out, err), code)
        self.assertEqual(out.getvalue(), result)
        self.assertEqual(err.getvalue(), message)
        self.assertEqual(argv, original)
        self.assertFalse(source.closed)
        if code == 2:
            self.assertEqual(source.tell(), 0)

    def test_empty_input_is_success(self):
        self.check_command(["ERR "], "", 0, "0\n", "")

    def test_single_and_duplicate_matches(self):
        self.check_command(["ERR "], "ERR disk", 0, "1\n", "")
        self.check_command(["ERR "], "ERR disk\nERROR disk\nERR disk", 0, "2\n", "")
        self.check_command([""], "ERR disk\n\n", 0, "2\n", "")

    def test_invalid_argument_count_does_not_read_input(self):
        for argv in ([], ["ERR", "INFO"]):
            self.check_command(argv, "sample\n", 2, "", "usage: tally PREFIX\n")


if __name__ == "__main__":
    unittest.main()
