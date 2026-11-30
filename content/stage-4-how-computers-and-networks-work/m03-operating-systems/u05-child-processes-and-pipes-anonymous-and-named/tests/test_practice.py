import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class WaitChild(unittest.TestCase):
    def test_reap_once_and_preserve_other_children(self):
        children = {4: 0, 6: None, 13: 7}
        self.assertEqual(practice.wait_child(children, 4), ("done", 0))
        self.assertEqual(children, {6: None, 13: 7})
        self.assertEqual(practice.wait_child(children, 4), ("missing", None))
        self.assertEqual(practice.wait_child(children, 13), ("done", 7))
        self.assertEqual(children, {6: None})

    def test_still_running_can_exit_later(self):
        children = {9: None}
        self.assertEqual(practice.wait_child(children, 8), ("missing", None))
        self.assertEqual(practice.wait_child(children, 9), ("pending", None))
        self.assertEqual(children, {9: None})
        children[9] = 2
        self.assertEqual(practice.wait_child(children, 9), ("done", 2))
        self.assertEqual(children, {})


class PipeRead(unittest.TestCase):
    def test_drain_then_eof(self):
        pipe = {"buffer": "abc", "writers": 0, "name": "inbox"}
        self.assertEqual(practice.pipe_read(pipe, 2), ("data", "ab"))
        self.assertEqual(pipe, {"buffer": "c", "writers": 0, "name": "inbox"})
        self.assertEqual(practice.pipe_read(pipe, 8), ("data", "c"))
        self.assertEqual(practice.pipe_read(pipe, 1), ("eof", ""))
        self.assertEqual(pipe["buffer"], "")

    def test_wait_then_read(self):
        pipe = {"buffer": "", "writers": 2}
        self.assertEqual(practice.pipe_read(pipe, 1), ("wait", ""))
        pipe["buffer"] = "db"
        self.assertEqual(practice.pipe_read(pipe, 1), ("data", "d"))
        self.assertEqual(practice.pipe_read(pipe, 5), ("data", "b"))
        self.assertEqual(practice.pipe_read(pipe, 5), ("wait", ""))
        self.assertEqual(pipe, {"buffer": "", "writers": 2})


class PipeTrace(unittest.TestCase):
    def test_interleaved_reads_and_closes(self):
        events = [("read", 3), ("write", "a"), ("write", "bc"), ("read", 2), ("close", None),
                  ("read", 4), ("read", 1), ("close", None), ("read", 1)]
        original = events[:]
        self.assertEqual(practice.pipe_trace(2, events),
                         [("wait", ""), ("data", "ab"), ("data", "c"), ("wait", ""), ("eof", "")])
        self.assertEqual(events, original)

    def test_drains_after_last_close(self):
        self.assertEqual(practice.pipe_trace(1, [("write", "ok"), ("close", None),
                                                ("read", 3), ("read", 3)]),
                         [("data", "ok"), ("eof", "")])
        self.assertEqual(practice.pipe_trace(0, [("read", 1)]), [("eof", "")])
        self.assertEqual(practice.pipe_trace(2, []), [])
