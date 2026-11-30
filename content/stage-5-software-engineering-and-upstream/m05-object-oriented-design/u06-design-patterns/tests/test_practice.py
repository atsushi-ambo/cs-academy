import runpy
import unittest

from pathlib import Path
from types import SimpleNamespace

source = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"
practice = SimpleNamespace(**runpy.run_path(str(source)))


class Factory(unittest.TestCase):
    def test_memory_instances_are_independent(self):
        left = practice.make_sink("memory")
        right = practice.make_sink("memory")
        self.assertIsInstance(left, practice.MemorySink)
        left.send("db down")
        self.assertEqual(left.messages, ["db down"])
        self.assertEqual(right.messages, [])

    def test_quiet_is_an_explicit_choice(self):
        sink = practice.make_sink("quiet")
        self.assertIsInstance(sink, practice.NullSink)
        self.assertIsNot(sink, practice.make_sink("quiet"))
        with self.assertRaises(ValueError):
            practice.make_sink("other")


class Adapter(unittest.TestCase):
    def test_adapters_keep_their_own_logs(self):
        first_log = practice.LegacyLog()
        second_log = practice.LegacyLog()
        first = practice.LogAdapter(first_log)
        second = practice.LogAdapter(second_log)

        first.send("db")
        second.send("edge")

        self.assertEqual(first_log.entries, [("ALERT", "db")])
        self.assertEqual(second_log.entries, [("ALERT", "edge")])

    def test_forwards_to_the_given_legacy_log(self):
        log = practice.LegacyLog()
        adapter = practice.LogAdapter(log)
        self.assertIsNone(adapter.send("db"))
        self.assertIsNone(adapter.send(""))
        self.assertEqual(log.entries, [("ALERT", "db"), ("ALERT", "")])

    def test_supports_another_object_with_write(self):
        class LastOnly:
            def write(self, level, text):
                self.last = (level, text)
                return True

        log = LastOnly()
        self.assertIsNone(practice.LogAdapter(log).send("edge"))
        self.assertEqual(log.last, ("ALERT", "edge"))


class Delivery(unittest.TestCase):
    def test_policy_called_once_per_message_and_in_order(self):
        checked = []
        sink = practice.MemorySink()
        messages = ["ERR db", "OK", "ERR db", ""]
        original = messages[:]

        def policy(message):
            checked.append(message)
            return message.startswith("ERR ")

        self.assertEqual(practice.deliver(messages, policy, sink), 2)
        self.assertEqual(sink.messages, ["ERR db", "ERR db"])
        self.assertEqual(checked, original)
        self.assertEqual(messages, original)

    def test_empty_and_alternate_policy(self):
        sink = practice.MemorySink()
        self.assertEqual(practice.deliver([], lambda text: True, sink), 0)
        self.assertEqual(sink.messages, [])
        self.assertEqual(practice.deliver(["", "OK"], lambda text: True, sink), 2)
        self.assertEqual(sink.messages, ["", "OK"])

    def test_propagates_sink_error(self):
        class ClosedSink:
            def send(self, message):
                raise ValueError("closed")

        with self.assertRaisesRegex(ValueError, "closed"):
            practice.deliver(["ERR"], lambda text: True, ClosedSink())

    def test_propagates_policy_error(self):
        def policy(message):
            raise ValueError("bad policy")

        sink = practice.MemorySink()
        with self.assertRaisesRegex(ValueError, "bad policy"):
            practice.deliver(["ERR"], policy, sink)
        self.assertEqual(sink.messages, [])
