import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class CheckRackPowerRedundancy(unittest.TestCase):
    def test_survives_with_headroom(self):
        result = practice.check_rack_power_redundancy([10.4, 10.6, 12.0], 40.0, 35.0)
        self.assertEqual(
            result,
            {"total_kw": 33.0, "survives_single_feed_loss": True, "headroom_kw": 2.0},
        )

    def test_exact_boundary(self):
        result = practice.check_rack_power_redundancy([15.0, 15.0], 30.0, 45.0)
        self.assertEqual(
            result,
            {"total_kw": 30.0, "survives_single_feed_loss": True, "headroom_kw": 0.0},
        )

    def test_exceeds_weaker_feed(self):
        result = practice.check_rack_power_redundancy([20.1, 15.2], 40.0, 35.0)
        self.assertEqual(
            result,
            {"total_kw": 35.3, "survives_single_feed_loss": False, "headroom_kw": -0.3},
        )

    def test_empty_rack(self):
        result = practice.check_rack_power_redundancy([], 25.0, 25.0)
        self.assertEqual(
            result,
            {"total_kw": 0.0, "survives_single_feed_loss": True, "headroom_kw": 25.0},
        )


class AuditGoldenBom(unittest.TestCase):
    def test_mixed_compliance_and_drift(self):
        expected = {"bios": "2.4", "bmc": "1.9", "nic_fw": "28.39"}
        inventory = {
            "node-03": {"bios": "2.4", "bmc": "1.9", "nic_fw": "28.39"},
            "node-01": {"bios": "2.4", "bmc": "1.9", "nic_fw": "28.39"},
            "node-02": {"bios": "2.3"},
        }
        result = practice.audit_golden_bom(inventory, expected)
        self.assertEqual(result["compliant"], ["node-01", "node-03"])
        self.assertEqual(
            result["drift"],
            {
                "node-02": {
                    "missing": ["bmc", "nic_fw"],
                    "mismatched": {"bios": {"actual": "2.3", "expected": "2.4"}},
                }
            },
        )

    def test_all_compliant(self):
        expected = {"bios": "1.0"}
        inventory = {"b": {"bios": "1.0"}, "a": {"bios": "1.0"}}
        self.assertEqual(
            practice.audit_golden_bom(inventory, expected),
            {"compliant": ["a", "b"], "drift": {}},
        )

    def test_empty_inventory(self):
        self.assertEqual(
            practice.audit_golden_bom({}, {"bios": "1.0"}),
            {"compliant": [], "drift": {}},
        )


class PlanProvisioningResume(unittest.TestCase):
    def test_mixed_stages_and_failures(self):
        node_stages = {
            "node-d": {"stage": "in_service", "failed": False},
            "node-a": {"stage": "in_service", "failed": False},
            "node-c": {"stage": "os_installed", "failed": False},
            "node-b": {"stage": "discovered", "failed": False},
            "node-e": {"stage": "pxe_booted", "failed": True},
            "node-f": {"stage": "in_service", "failed": True},
        }
        result = practice.plan_provisioning_resume(node_stages)
        self.assertEqual(
            result,
            {
                "ready": ["node-a", "node-d"],
                "resume_at": {"node-c": "configured", "node-b": "pxe_booted"},
                "quarantined": ["node-e", "node-f"],
            },
        )

    def test_all_pipeline_steps_advance(self):
        node_stages = {
            "n1": {"stage": "discovered", "failed": False},
            "n2": {"stage": "pxe_booted", "failed": False},
            "n3": {"stage": "os_installed", "failed": False},
            "n4": {"stage": "configured", "failed": False},
            "n5": {"stage": "accepted", "failed": False},
        }
        result = practice.plan_provisioning_resume(node_stages)
        self.assertEqual(
            result["resume_at"],
            {
                "n1": "pxe_booted",
                "n2": "os_installed",
                "n3": "configured",
                "n4": "accepted",
                "n5": "in_service",
            },
        )
        self.assertEqual(result["ready"], [])
        self.assertEqual(result["quarantined"], [])

    def test_unknown_stage_raises(self):
        with self.assertRaises(ValueError):
            practice.plan_provisioning_resume({"bad": {"stage": "unknown", "failed": False}})

    def test_unknown_stage_raises_even_when_failed(self):
        with self.assertRaises(ValueError):
            practice.plan_provisioning_resume({"bad": {"stage": "unknown", "failed": True}})


if __name__ == "__main__":
    unittest.main()
