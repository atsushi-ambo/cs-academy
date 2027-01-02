import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class TopoApplyOrder(unittest.TestCase):
    def test_empty_graph(self):
        self.assertEqual(practice.topo_apply_order({}), [])

    def test_diamond_lexicographical(self):
        resources = {
            "app": ["subnet", "sg"],
            "subnet": ["vpc"],
            "sg": ["vpc"],
            "vpc": [],
        }
        self.assertEqual(practice.topo_apply_order(resources), ["vpc", "sg", "subnet", "app"])

    def test_multiple_roots_deterministic(self):
        resources = {"c": [], "a": [], "b": ["a"]}
        self.assertEqual(practice.topo_apply_order(resources), ["a", "b", "c"])

    def test_duplicate_dependency_entries(self):
        resources = {"app": ["vpc", "vpc"], "vpc": []}
        self.assertEqual(practice.topo_apply_order(resources), ["vpc", "app"])

    def test_missing_dependency_raises(self):
        with self.assertRaises(ValueError):
            practice.topo_apply_order({"subnet": ["vpc"]})

    def test_cycle_raises(self):
        with self.assertRaises(ValueError):
            practice.topo_apply_order({"a": ["b"], "b": ["a"]})

    def test_self_cycle_raises(self):
        with self.assertRaises(ValueError):
            practice.topo_apply_order({"a": ["a"]})


class DetectIacDrift(unittest.TestCase):
    def test_all_buckets(self):
        state = {"vpc": "10.0.0.0/16", "sg": "443", "db": "v1"}
        live = {"vpc": "10.0.0.0/16", "sg": "22", "db": "v1"}
        desired = {"vpc": "10.0.0.0/16", "sg": "443", "db": "v2", "cache": "v1"}
        self.assertEqual(
            practice.detect_iac_drift(state, live, desired),
            {
                "in_sync": ["vpc"],
                "external_drift": ["sg"],
                "pending_apply": ["cache", "db"],
            },
        )

    def test_none_vs_missing_sentinel(self):
        state = {"opt_a": None, "opt_b": None}
        live = {"opt_b": None}
        desired = {"opt_a": None, "opt_b": None, "opt_c": None}
        self.assertEqual(
            practice.detect_iac_drift(state, live, desired),
            {
                "in_sync": ["opt_b"],
                "external_drift": ["opt_a"],
                "pending_apply": ["opt_c"],
            },
        )

    def test_unmanaged_live_and_deleted_desired(self):
        state = {"old": "x"}
        live = {"old": "x", "rogue": "y"}
        desired = {}
        self.assertEqual(
            practice.detect_iac_drift(state, live, desired),
            {
                "in_sync": [],
                "external_drift": ["rogue"],
                "pending_apply": ["old"],
            },
        )

    def test_empty_maps(self):
        self.assertEqual(
            practice.detect_iac_drift({}, {}, {}),
            {"in_sync": [], "external_drift": [], "pending_apply": []},
        )


class EvaluatePlanGuards(unittest.TestCase):
    def test_allows_safe_changes_on_protected_types(self):
        plan = [
            {"address": "db.main", "type": "rds", "action": "create"},
            {"address": "vpc.main", "type": "vpc", "action": "update"},
            {"address": "tmp.vm", "type": "ec2", "action": "delete"},
        ]
        self.assertEqual(
            practice.evaluate_plan_guards(plan, ["rds", "vpc"]),
            {"allowed": True, "blocked": []},
        )

    def test_blocks_delete_and_replace_preserving_order(self):
        plan = [
            {"address": "vpc.zeta", "type": "vpc", "action": "replace"},
            {"address": "ec2.web", "type": "ec2", "action": "delete"},
            {"address": "db.alpha", "type": "rds", "action": "delete"},
            {"address": "db.beta", "type": "rds", "action": "update"},
        ]
        self.assertEqual(
            practice.evaluate_plan_guards(plan, ["rds", "vpc"]),
            {"allowed": False, "blocked": ["vpc.zeta", "db.alpha"]},
        )

    def test_empty_plan_or_protected(self):
        self.assertEqual(
            practice.evaluate_plan_guards([], ["rds"]),
            {"allowed": True, "blocked": []},
        )
        plan = [{"address": "db.main", "type": "rds", "action": "delete"}]
        self.assertEqual(
            practice.evaluate_plan_guards(plan, []),
            {"allowed": True, "blocked": []},
        )


if __name__ == "__main__":
    unittest.main()
