import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class Request(unittest.TestCase):
    def test_select_the_call(self):
        files = {"a": 9, "b": 0}
        self.assertEqual(practice.request(52, "getpid", "a", files), ("ok", 52))
        self.assertEqual(practice.request(71, "getpid", None, files), ("ok", 71))
        self.assertEqual(practice.request(52, "stat_size", "a", files), ("ok", 9))
        self.assertEqual(practice.request(52, "stat_size", "b", files), ("ok", 0))
        self.assertEqual(files, {"a": 9, "b": 0})

    def test_errors_differ(self):
        self.assertEqual(practice.request(52, "stat_size", "x", {}), ("missing", None))
        self.assertEqual(practice.request(52, "stat_size", None, {"x": 0}), ("missing", None))
        self.assertEqual(practice.request(52, "open", "a", {"a": 2}), ("unknown", None))


class Timeline(unittest.TestCase):
    def test_read_then_resume(self):
        events = ["dispatch", "read", "dispatch", "input", "dispatch", "exit"]
        self.assertEqual(practice.timeline("ready", events),
                         ["running", "blocked", "blocked", "ready", "running", "exited"])
        self.assertEqual(events, ["dispatch", "read", "dispatch", "input", "dispatch", "exit"])

    def test_empty_tick_and_exit(self):
        self.assertEqual(practice.timeline("ready", []), [])
        self.assertEqual(practice.timeline("running", ["tick", "dispatch", "exit", "tick"]),
                         ["ready", "running", "exited", "exited"])
        self.assertEqual(practice.timeline("blocked", ["input", "input", "other"]),
                         ["ready", "ready", "ready"])


class RunTurns(unittest.TestCase):
    def test_rotate_and_remove(self):
        jobs = [(7, 2), (9, 1), (4, 3)]
        self.assertEqual(practice.run_turns(jobs), [7, 9, 4, 7, 4, 4])
        self.assertEqual(jobs, [(7, 2), (9, 1), (4, 3)])
        self.assertEqual(practice.run_turns([(9, 1), (7, 2)]), [9, 7, 7])

    def test_empty_and_one(self):
        self.assertEqual(practice.run_turns([]), [])
        self.assertEqual(practice.run_turns([(14, 1)]), [14])
        self.assertEqual(practice.run_turns([(25, 4)]), [25, 25, 25, 25])
