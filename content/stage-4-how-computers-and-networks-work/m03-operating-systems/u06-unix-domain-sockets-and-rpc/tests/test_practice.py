import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class CollectFrames(unittest.TestCase):
    def test_split_and_combined_frames(self):
        chunks = ["pi", "ng\npo", "ng\n", "next"]
        self.assertEqual(practice.collect_frames(chunks), (["ping", "pong"], "next"))
        self.assertEqual(chunks, ["pi", "ng\npo", "ng\n", "next"])
        self.assertEqual(practice.collect_frames(["a\nb\n", "c\n"]), (["a", "b", "c"], ""))

    def test_empty_frames_and_tail(self):
        self.assertEqual(practice.collect_frames([]), ([], ""))
        self.assertEqual(practice.collect_frames(["", "\n", "\n", ""]), (["", ""], ""))
        self.assertEqual(practice.collect_frames(["sta", "", "tus"]), ([], "status"))


class Dispatch(unittest.TestCase):
    def test_success_preserves_request_and_id(self):
        request = {"id": 7, "method": "add", "args": [-2, 4]}
        self.assertEqual(practice.dispatch(request), {"id": 7, "result": 2})
        self.assertEqual(request, {"id": 7, "method": "add", "args": [-2, 4]})
        self.assertEqual(practice.dispatch({"id": 0, "method": "ping", "args": []}),
                         {"id": 0, "result": "pong"})
        self.assertEqual(practice.dispatch({"id": 19, "method": "add", "args": [0, 0]}),
                         {"id": 19, "result": 0})

    def test_wrong_count_and_unknown_method(self):
        for method, args in (("ping", [2]), ("add", []), ("add", [1]), ("add", [1, 2, 3])):
            self.assertEqual(practice.dispatch({"id": 8, "method": method, "args": args}),
                             {"id": 8, "error": "wrong arguments"})
        self.assertEqual(practice.dispatch({"id": 11, "method": "size", "args": []}),
                         {"id": 11, "error": "unknown method"})
        self.assertEqual(practice.dispatch({"id": 12, "method": "size", "args": [1]}),
                         {"id": 12, "error": "unknown method"})


class Deliver(unittest.TestCase):
    def test_out_of_order_and_errors(self):
        pending = {7: "count", 9: "ping", 20: "later"}
        ping = {"id": 9, "result": "pong"}
        count = {"id": 7, "error": "failed"}
        replies = [ping, count]
        self.assertEqual(practice.deliver(pending, replies), [("ping", ping), ("count", count)])
        self.assertEqual(pending, {20: "later"})
        self.assertEqual(replies, [{"id": 9, "result": "pong"}, {"id": 7, "error": "failed"}])

    def test_unknown_and_duplicate(self):
        pending = {0: "", 4: "next"}
        first = {"id": 0, "result": 0}
        replies = [{"id": 100, "result": 8}, first, {"id": 0, "result": 9}]
        self.assertEqual(practice.deliver(pending, replies), [("", first)])
        self.assertEqual(pending, {4: "next"})
        self.assertEqual(practice.deliver(pending, []), [])
        self.assertEqual(practice.deliver({}, replies), [])
