import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


def _healthy_report():
    return {
        "bom_ok": True,
        "dcgm_ok": True,
        "max_temp_c": 78.5,
        "uncorrectable_ecc": 0,
        "critical_xids": 0,
        "nccl_busbw_gbps": 350.0,
        "smoke_job_ok": True,
    }


class EvaluateAcceptanceGate(unittest.TestCase):
    def setUp(self):
        self.thresholds = {"max_temp_c": 85.0, "min_busbw_gbps": 300.0}

    def test_healthy_node_passes(self):
        result = practice.evaluate_acceptance_gate(_healthy_report(), self.thresholds)
        self.assertEqual(result, {"passed": True, "reasons": []})

    def test_exact_boundaries_pass(self):
        report = _healthy_report()
        report["max_temp_c"] = 85.0
        report["nccl_busbw_gbps"] = 300.0
        result = practice.evaluate_acceptance_gate(report, self.thresholds)
        self.assertEqual(result, {"passed": True, "reasons": []})

    def test_collects_all_reasons_in_fixed_order_with_missing_nccl(self):
        report = {
            "bom_ok": False,
            "dcgm_ok": False,
            "max_temp_c": 91.0,
            "uncorrectable_ecc": 2,
            "critical_xids": 1,
            "nccl_busbw_gbps": None,
            "smoke_job_ok": False,
        }
        result = practice.evaluate_acceptance_gate(report, self.thresholds)
        self.assertEqual(
            result,
            {
                "passed": False,
                "reasons": [
                    "bom_mismatch",
                    "dcgm_failed",
                    "over_temperature",
                    "ecc_uncorrectable",
                    "critical_xid",
                    "nccl_missing",
                    "smoke_job_failed",
                ],
            },
        )

    def test_nccl_below_threshold(self):
        report = _healthy_report()
        report["nccl_busbw_gbps"] = 299.9
        result = practice.evaluate_acceptance_gate(report, self.thresholds)
        self.assertEqual(
            result,
            {"passed": False, "reasons": ["nccl_below_threshold"]},
        )


class TriageXidIncident(unittest.TestCase):
    def test_empty_is_healthy(self):
        self.assertEqual(practice.triage_xid_incident([]), "healthy")

    def test_single_categories(self):
        for code in (48, 74, 79, 95):
            self.assertEqual(practice.triage_xid_incident([code]), "rma_quarantine")
        for code in (63, 64, 94):
            self.assertEqual(practice.triage_xid_incident([code]), "drain_reset_retest")
        for code in (13, 31, 43):
            self.assertEqual(practice.triage_xid_incident([code]), "app_or_driver_check")

    def test_mixed_priority(self):
        self.assertEqual(
            practice.triage_xid_incident([13, 64, 79]),
            "rma_quarantine",
        )
        self.assertEqual(
            practice.triage_xid_incident([31, 94, 999]),
            "drain_reset_retest",
        )
        self.assertEqual(
            practice.triage_xid_incident([43, 888]),
            "app_or_driver_check",
        )

    def test_unknown_only(self):
        self.assertEqual(practice.triage_xid_incident([12, 999]), "manual_investigation")


class ComputeFleetOpsMetrics(unittest.TestCase):
    def test_invalid_available_gpu_hours(self):
        with self.assertRaises(ValueError):
            practice.compute_fleet_ops_metrics(10, 0, 5, 4, [30])
        with self.assertRaises(ValueError):
            practice.compute_fleet_ops_metrics(10, -100, 5, 4, [30])

    def test_typical_fleet_week(self):
        result = practice.compute_fleet_ops_metrics(
            allocated_gpu_h=800.0,
            available_gpu_h=1000.0,
            active_compute_h=620.0,
            goodput_h=540.0,
            mttr_mins=[45, 75, 30],
        )
        self.assertEqual(
            result,
            {
                "allocation_rate_pct": 80.0,
                "utilization_pct": 77.5,
                "goodput_pct": 67.5,
                "mean_mttr_min": 50.0,
            },
        )

    def test_zero_allocated_and_empty_mttr(self):
        result = practice.compute_fleet_ops_metrics(
            allocated_gpu_h=0.0,
            available_gpu_h=500.0,
            active_compute_h=0.0,
            goodput_h=0.0,
            mttr_mins=[],
        )
        self.assertEqual(
            result,
            {
                "allocation_rate_pct": 0.0,
                "utilization_pct": 0.0,
                "goodput_pct": 0.0,
                "mean_mttr_min": 0.0,
            },
        )

    def test_rounding_to_one_decimal(self):
        result = practice.compute_fleet_ops_metrics(
            allocated_gpu_h=300,
            available_gpu_h=900,
            active_compute_h=200,
            goodput_h=100,
            mttr_mins=[10, 20, 25],
        )
        self.assertEqual(
            result,
            {
                "allocation_rate_pct": 33.3,
                "utilization_pct": 66.7,
                "goodput_pct": 33.3,
                "mean_mttr_min": 18.3,
            },
        )


if __name__ == "__main__":
    unittest.main()
