import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class MergeSettings(unittest.TestCase):
    def test_workspace_overrides(self):
        user = {"tabSize": 4, "theme": "dark"}
        ws = {"tabSize": 2, "formatOnSave": True}
        result = practice.merge_settings(user, ws)
        self.assertEqual(result, {"tabSize": 2, "theme": "dark", "formatOnSave": True})
        self.assertEqual(user, {"tabSize": 4, "theme": "dark"})
        self.assertEqual(ws, {"tabSize": 2, "formatOnSave": True})

    def test_empty_workspace(self):
        self.assertEqual(practice.merge_settings({"a": 1}, {}), {"a": 1})


class TraceUntilBreakpoint(unittest.TestCase):
    def test_pause_before_line(self):
        lines = ["SET total 10", "ADD total 5", "ADD total 1"]
        self.assertEqual(practice.trace_until_breakpoint(lines, 2), {"total": 10})
        self.assertEqual(practice.trace_until_breakpoint(lines, 3), {"total": 15})

    def test_pause_at_line_one(self):
        self.assertEqual(practice.trace_until_breakpoint(["SET a 1"], 1), {})

    def test_no_hit_runs_all(self):
        lines = ["SET a 2", "ADD a 3"]
        self.assertEqual(practice.trace_until_breakpoint(lines, 99), {"a": 5})


if __name__ == "__main__":
    unittest.main()
