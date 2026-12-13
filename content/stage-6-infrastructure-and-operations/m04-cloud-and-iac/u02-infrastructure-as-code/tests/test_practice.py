import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class PlanChanges(unittest.TestCase):
    def test_all_four_actions(self):
        current = {"vpc": {"cidr": "10.0.0.0/16"}, "web": {"count": 2}, "old": {"count": 1}}
        desired = {"vpc": {"cidr": "10.0.0.0/16"}, "web": {"count": 3}, "db": {"size": "small"}}
        self.assertEqual(
            practice.plan_changes(current, desired),
            {"vpc": "noop", "web": "update", "old": "delete", "db": "create"},
        )


class DetectDrift(unittest.TestCase):
    def test_changed_missing_and_extra(self):
        state = {"vpc": {"cidr": "10.0.0.0/16"}, "sg": {"port": 443}, "gone": {"x": 1}}
        live = {"vpc": {"cidr": "10.0.0.0/16"}, "sg": {"port": 22}, "rogue": {"x": 2}}
        self.assertEqual(practice.detect_drift(state, live), ["gone", "rogue", "sg"])

    def test_no_drift(self):
        self.assertEqual(practice.detect_drift({"a": {"x": 1}}, {"a": {"x": 1}}), [])


class ApplyPlan(unittest.TestCase):
    def test_apply_and_idempotency(self):
        current = {"vpc": {"cidr": "10.0.0.0/16"}, "old": {"k": 1}}
        desired = {"vpc": {"cidr": "10.0.0.0/16"}, "web": {"count": 2}}
        new_state, counts = practice.apply_plan(current, desired)
        self.assertEqual(new_state, desired)
        self.assertEqual(counts, {"create": 1, "update": 0, "delete": 1, "noop": 1})
        new_state["web"]["count"] = 99
        self.assertEqual(desired["web"]["count"], 2)

        _, second_counts = practice.apply_plan(desired, desired)
        self.assertEqual(second_counts, {"create": 0, "update": 0, "delete": 0, "noop": 2})
