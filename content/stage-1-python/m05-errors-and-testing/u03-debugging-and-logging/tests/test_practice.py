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


class FormatDebugState(unittest.TestCase):
    def test_string_with_space(self):
        self.assertEqual(m.format_debug_state("host", "web01 "), "host='web01 '")

    def test_int_and_none(self):
        self.assertEqual(m.format_debug_state("port", 443), "port=443")
        self.assertEqual(m.format_debug_state("err", None), "err=None")


class FilterByLevel(unittest.TestCase):
    def test_filters_below_threshold(self):
        records = [
            ("DEBUG", "trace"),
            ("INFO", "started"),
            ("WARNING", "disk 85%"),
            ("ERROR", "timeout"),
        ]
        self.assertEqual(
            m.filter_by_level(records, min_level="WARNING"),
            ["disk 85%", "timeout"],
        )

    def test_default_min_level_is_info(self):
        records = [("DEBUG", "d"), ("INFO", "i"), ("CRITICAL", "c")]
        self.assertEqual(m.filter_by_level(records), ["i", "c"])

    def test_unknown_level_raises(self):
        with self.assertRaises(ValueError):
            m.filter_by_level([("INFO", "ok")], min_level="TRACE")
        with self.assertRaises(ValueError):
            m.filter_by_level([("FATAL", "bad")], min_level="INFO")


class CollectLogLines(unittest.TestCase):
    def test_captures_formatted_lines(self):
        entries = [
            ("DEBUG", "skip"),
            ("INFO", "boot"),
            ("WARNING", "high cpu"),
            ("ERROR", "db down"),
        ]
        self.assertEqual(
            m.collect_log_lines(entries, min_level="WARNING"),
            ["WARNING:high cpu", "ERROR:db down"],
        )

    def test_empty_entries(self):
        self.assertEqual(m.collect_log_lines([], min_level="DEBUG"), [])

    def test_unknown_level_raises(self):
        with self.assertRaises(ValueError):
            m.collect_log_lines([("INFO", "x")], min_level="NOPE")


if __name__ == "__main__":
    unittest.main()
