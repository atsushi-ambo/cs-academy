import runpy
import unittest

from pathlib import Path
from types import SimpleNamespace

source = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"
practice = SimpleNamespace(**runpy.run_path(str(source)))


class RuleTests(unittest.TestCase):
    def test_boundaries(self):
        rule = practice.LatencyRule(300)
        self.assertEqual(rule.label(299), "ok")
        self.assertEqual(rule.label(300), "slow")
        self.assertEqual(rule.label(301), "slow")

    def test_independent_rules_and_zero(self):
        first = practice.LatencyRule(0)
        second = practice.LatencyRule(1)
        self.assertEqual(first.label(0), "slow")
        self.assertEqual(second.label(0), "ok")
        self.assertEqual(first.label(0), "slow")


class GroupTests(unittest.TestCase):
    def test_creates_parts_in_order(self):
        labels = ["db", "edge", "db"]
        group = practice.ProbeGroup(labels)
        self.assertEqual(labels, ["db", "edge", "db"])
        labels.clear()
        self.assertEqual([probe.label for probe in group.probes], ["db", "edge", "db"])
        self.assertTrue(all(isinstance(probe, practice.Probe) for probe in group.probes))
        self.assertIsNot(group.probes[0], group.probes[2])

    def test_empty_and_other_group(self):
        self.assertEqual(practice.ProbeGroup([]).probes, [])
        first = practice.ProbeGroup(["db"])
        second = practice.ProbeGroup(["db"])
        self.assertIsNot(first.probes, second.probes)
        self.assertIsNot(first.probes[0], second.probes[0])


class MonitorTests(unittest.TestCase):
    def test_unknown_label_does_not_send(self):
        calls = []

        class Rule:
            def label(self, ms):
                calls.append(ms)
                return "unknown"

        sink = practice.MemorySink()
        self.assertIs(practice.Monitor(Rule(), sink).record("edge", 12), False)
        self.assertEqual(calls, [12])
        self.assertEqual(sink.messages, [])

    def test_delegates_once_and_keeps_wire_text(self):
        class Rule:
            def __init__(self):
                self.calls = []

            def label(self, ms):
                self.calls.append(ms)
                if ms == 8:
                    return "slow"
                return "ok"

        rule = Rule()
        sink = practice.MemorySink()
        monitor = practice.Monitor(rule, sink)
        self.assertIs(monitor.record("db", 8), True)
        self.assertIs(monitor.record("db", 9), False)
        self.assertEqual(rule.calls, [8, 9])
        self.assertEqual(sink.messages, ["slow db"])

    def test_can_share_injected_parts(self):
        class Rule:
            def label(self, ms):
                return "slow"

        sink = practice.MemorySink()
        rule = Rule()
        first = practice.Monitor(rule, sink)
        second = practice.Monitor(rule, sink)
        first.record("db", 0)
        second.record("web", 1)
        self.assertEqual(sink.messages, ["slow db", "slow web"])

    def test_sink_error_reaches_the_caller(self):
        class Rule:
            def label(self, ms):
                return "slow"

        class Sink:
            def send(self, message):
                raise ValueError("closed")

        with self.assertRaisesRegex(ValueError, "closed"):
            practice.Monitor(Rule(), Sink()).record("db", 8)
