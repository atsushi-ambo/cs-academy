import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class StageFile(unittest.TestCase):
    def test_update(self):
        work = {"a": "v2"}
        index = {"a": "v1", "b": "x"}
        self.assertEqual(practice.stage_file(work, index, "a"), {"a": "v2", "b": "x"})
        self.assertEqual(work, {"a": "v2"})
        self.assertEqual(index, {"a": "v1", "b": "x"})

    def test_empty_file(self):
        self.assertEqual(practice.stage_file({"a": ""}, {}, "a"), {"a": ""})

    def test_passes_over_other_work(self):
        self.assertEqual(practice.stage_file({"a": "1", "b": "2"}, {}, "a"), {"a": "1"})


class MakeCommit(unittest.TestCase):
    def test_first_commit(self):
        self.assertEqual(practice.make_commit({"a": "ok"}, None, "start"), {"files": {"a": "ok"}, "parent": None, "message": "start"})

    def test_frozen_snapshot(self):
        index = {"a": "v1"}
        commit = practice.make_commit(index, "A", "update")
        self.assertEqual(index, {"a": "v1"})
        index["a"] = "v2"
        self.assertEqual(commit, {"files": {"a": "v1"}, "parent": "A", "message": "update"})

    def test_empty_index(self):
        self.assertEqual(practice.make_commit({}, "A", "remove files"), {"files": {}, "parent": "A", "message": "remove files"})


class LogMessages(unittest.TestCase):
    def test_chain(self):
        history = {"B": {"parent": "Q", "message": "first"},
                   "Q": {"parent": None, "message": "start"},
                   "C": {"parent": "B", "message": "last"},
                   "D": {"parent": "Q", "message": "other"}}
        self.assertEqual(practice.log_messages(history, "C"), ["last", "first", "start"])
        self.assertEqual(history["C"], {"parent": "B", "message": "last"})

    def test_no_head(self):
        self.assertEqual(practice.log_messages({}, None), [])

    def test_one(self):
        self.assertEqual(practice.log_messages({"Z": {"parent": None, "message": ""}}, "Z"), [""])



if __name__ == "__main__":
    unittest.main()
