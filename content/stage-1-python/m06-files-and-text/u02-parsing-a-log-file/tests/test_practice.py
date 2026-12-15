import importlib.util
import os
import pathlib
import unittest

UNIT_DIR = pathlib.Path(__file__).resolve().parent.parent
TARGET = os.environ.get("CS_ACADEMY_TARGET", "exercises")
if TARGET not in {"exercises", "solutions"}:
    raise SystemExit("CS_ACADEMY_TARGET must be 'exercises' or 'solutions'")

_spec = importlib.util.spec_from_file_location(
    "practice", UNIT_DIR / TARGET / "practice.py"
)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


class ParseLogLine(unittest.TestCase):
    def test_valid_line_with_colons_in_message(self):
        self.assertEqual(
            m.parse_log_line("[error] api01: upstream 10.0.0.5:8080 refused"),
            {
                "level": "ERROR",
                "host": "api01",
                "message": "upstream 10.0.0.5:8080 refused",
            },
        )

    def test_blank_and_comment_lines(self):
        self.assertIsNone(m.parse_log_line(""))
        self.assertIsNone(m.parse_log_line("   "))
        self.assertIsNone(m.parse_log_line("# comment"))

    def test_malformed_lines(self):
        self.assertIsNone(m.parse_log_line("ERROR api01: missing brackets"))
        self.assertIsNone(m.parse_log_line("[ERROR] api01 missing colon"))
        self.assertIsNone(m.parse_log_line("[ERROR] : empty host"))
        self.assertIsNone(m.parse_log_line("[ERROR] api01:   "))


class CountByLevel(unittest.TestCase):
    def test_counts_valid_lines(self):
        lines = [
            "# header",
            "[INFO] web01: boot",
            "",
            "[error] db01: timeout at 12:00",
            "corrupted",
            "[INFO] web02: ready",
        ]
        self.assertEqual(m.count_by_level(lines), {"INFO": 2, "ERROR": 1})

    def test_empty(self):
        self.assertEqual(m.count_by_level([]), {})


class ExtractHostErrors(unittest.TestCase):
    def test_filters_host_and_level(self):
        lines = [
            "[ERROR] db01: disk full",
            "[INFO] db01: checkpoint",
            "[ERROR] web01: 502 bad gateway",
            "[error] db01: replication lag 4:30",
            "bad line",
        ]
        self.assertEqual(
            m.extract_host_errors(lines, "db01"),
            ["disk full", "replication lag 4:30"],
        )

    def test_no_matches(self):
        self.assertEqual(m.extract_host_errors(["[INFO] db01: ok"], "db01"), [])


if __name__ == "__main__":
    unittest.main()
