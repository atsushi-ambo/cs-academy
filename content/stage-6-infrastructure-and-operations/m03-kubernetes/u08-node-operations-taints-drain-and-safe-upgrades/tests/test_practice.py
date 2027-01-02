import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class CanScheduleWithTaints(unittest.TestCase):
    def test_no_taints_or_only_prefer_no_schedule(self):
        self.assertTrue(practice.can_schedule_with_taints([], []))
        soft = [{"key": "spot", "value": "true", "effect": "PreferNoSchedule"}]
        self.assertTrue(practice.can_schedule_with_taints(soft, []))

    def test_equal_exact_match_and_mismatch(self):
        taints = [{"key": "dedicated", "value": "gpu", "effect": "NoSchedule"}]
        match = [{"key": "dedicated", "operator": "Equal", "value": "gpu", "effect": "NoSchedule"}]
        wrong_val = [{"key": "dedicated", "operator": "Equal", "value": "cpu", "effect": "NoSchedule"}]
        wrong_effect = [{"key": "dedicated", "operator": "Equal", "value": "gpu", "effect": "NoExecute"}]
        self.assertTrue(practice.can_schedule_with_taints(taints, match))
        self.assertFalse(practice.can_schedule_with_taints(taints, wrong_val))
        self.assertFalse(practice.can_schedule_with_taints(taints, wrong_effect))

    def test_exists_and_wildcards(self):
        taints = [{"key": "node.kubernetes.io/unreachable", "value": "1", "effect": "NoExecute"}]
        exists_key = [{"key": "node.kubernetes.io/unreachable", "operator": "Exists", "value": "", "effect": "NoExecute"}]
        wildcard_all = [{"key": "", "operator": "Exists", "value": "", "effect": ""}]
        self.assertTrue(practice.can_schedule_with_taints(taints, exists_key))
        self.assertTrue(practice.can_schedule_with_taints(taints, wildcard_all))

    def test_all_blocking_taints_must_match(self):
        taints = [
            {"key": "gpu", "value": "true", "effect": "NoSchedule"},
            {"key": "zone", "value": "a", "effect": "NoExecute"},
        ]
        partial = [{"key": "gpu", "operator": "Equal", "value": "true", "effect": "NoSchedule"}]
        full = [
            {"key": "gpu", "operator": "Equal", "value": "true", "effect": "NoSchedule"},
            {"key": "zone", "operator": "Exists", "value": "", "effect": ""},
        ]
        self.assertFalse(practice.can_schedule_with_taints(taints, partial))
        self.assertTrue(practice.can_schedule_with_taints(taints, full))


class CanEvictUnderPdb(unittest.TestCase):
    def test_negative_inputs_raise(self):
        with self.assertRaises(ValueError):
            practice.can_evict_under_pdb(-1, 2, 1)
        with self.assertRaises(ValueError):
            practice.can_evict_under_pdb(3, -1, 1)
        with self.assertRaises(ValueError):
            practice.can_evict_under_pdb(3, 2, -1)

    def test_exact_boundary_and_above(self):
        self.assertTrue(practice.can_evict_under_pdb(3, 2, 1))
        self.assertTrue(practice.can_evict_under_pdb(4, 2, 1))
        self.assertTrue(practice.can_evict_under_pdb(2, 2, 0))

    def test_below_min_available_denied(self):
        self.assertFalse(practice.can_evict_under_pdb(3, 2, 2))
        self.assertFalse(practice.can_evict_under_pdb(1, 2, 0))
        self.assertFalse(practice.can_evict_under_pdb(0, 1, 1))


class PlanRollingNodeUpgrade(unittest.TestCase):
    def test_empty_and_all_pass(self):
        self.assertEqual(
            practice.plan_rolling_node_upgrade([], {}),
            {"upgraded": [], "failed_node": None, "untouched": []},
        )
        self.assertEqual(
            practice.plan_rolling_node_upgrade(["n1", "n2", "n3"], {"n1": True, "n2": True, "n3": True}),
            {"upgraded": ["n1", "n2", "n3"], "failed_node": None, "untouched": []},
        )

    def test_halts_on_middle_failure(self):
        self.assertEqual(
            practice.plan_rolling_node_upgrade(
                ["node-a", "node-b", "node-c", "node-d"],
                {"node-a": True, "node-b": False, "node-c": True, "node-d": True},
            ),
            {"upgraded": ["node-a"], "failed_node": "node-b", "untouched": ["node-c", "node-d"]},
        )

    def test_halts_on_first_and_last_node(self):
        self.assertEqual(
            practice.plan_rolling_node_upgrade(["n1", "n2", "n3"], {"n1": False, "n2": True, "n3": True}),
            {"upgraded": [], "failed_node": "n1", "untouched": ["n2", "n3"]},
        )
        self.assertEqual(
            practice.plan_rolling_node_upgrade(["n1", "n2"], {"n1": True, "n2": False}),
            {"upgraded": ["n1"], "failed_node": "n2", "untouched": []},
        )

    def test_missing_gate_treated_as_failure(self):
        self.assertEqual(
            practice.plan_rolling_node_upgrade(["n1", "n2", "n3"], {"n1": True}),
            {"upgraded": ["n1"], "failed_node": "n2", "untouched": ["n3"]},
        )


if __name__ == "__main__":
    unittest.main()
