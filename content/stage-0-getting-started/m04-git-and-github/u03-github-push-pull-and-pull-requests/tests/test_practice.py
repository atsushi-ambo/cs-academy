import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class FetchBranches(unittest.TestCase):
    def test_keep_old_and_update(self):
        tracking = {"main": "A", "old": "Q"}
        server = {"main": "B", "tune": "C"}
        self.assertEqual(practice.fetch_branches(tracking, server), {"main": "B", "old": "Q", "tune": "C"})
        self.assertEqual(tracking, {"main": "A", "old": "Q"})
        self.assertEqual(server, {"main": "B", "tune": "C"})

    def test_empty_remote(self):
        self.assertEqual(practice.fetch_branches({"stale": "A"}, {}), {"stale": "A"})

    def test_first_fetch(self):
        self.assertEqual(practice.fetch_branches({}, {"new": "Q"}), {"new": "Q"})


class PushTip(unittest.TestCase):
    def test_first_push(self):
        self.assertEqual(practice.push_tip(None, "Z", ["Z"]), (True, "Z"))

    def test_fast_forward(self):
        self.assertEqual(practice.push_tip("A", "C", ["C", "B", "A"]), (True, "C"))

    def test_already_current(self):
        self.assertEqual(practice.push_tip("C", "C", ["C"]), (True, "C"))

    def test_diverged(self):
        reachable = ["B", "A"]
        self.assertEqual(practice.push_tip("C", "B", reachable), (False, "C"))
        self.assertEqual(reachable, ["B", "A"])


class PullFfOnly(unittest.TestCase):
    def test_same(self):
        self.assertEqual(practice.pull_ff_only("A", "A", ["A"], ["A"]), ("current", "A"))

    def test_local_ahead(self):
        self.assertEqual(practice.pull_ff_only("B", "A", ["B", "A"], ["A"]), ("current", "B"))

    def test_remote_ahead(self):
        self.assertEqual(practice.pull_ff_only("A", "B", ["A"], ["B", "A"]), ("advanced", "B"))

    def test_split(self):
        local_history = ["B", "A"]
        fetched_history = ["C", "A"]
        self.assertEqual(practice.pull_ff_only("B", "C", local_history, fetched_history), ("diverged", "B"))
        self.assertEqual(local_history, ["B", "A"])
        self.assertEqual(fetched_history, ["C", "A"])



if __name__ == "__main__":
    unittest.main()
