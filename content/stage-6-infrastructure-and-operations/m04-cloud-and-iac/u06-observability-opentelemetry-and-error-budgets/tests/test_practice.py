import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class BuildTraceSummary(unittest.TestCase):
    def test_empty_spans(self):
        self.assertEqual(
            practice.build_trace_summary([]),
            {
                "root_id": None,
                "span_count": 0,
                "error_count": 0,
                "slowest_service": None,
            },
        )

    def test_out_of_order_root_and_errors(self):
        spans = [
            {"id": "s2", "parent": "s1", "service": "db", "duration_ms": 180.5, "error": True},
            {"id": "s3", "parent": "s1", "service": "cache", "duration_ms": 12.0, "error": True},
            {"id": "s1", "parent": None, "service": "gateway", "duration_ms": 150.0, "error": False},
        ]
        self.assertEqual(
            practice.build_trace_summary(spans),
            {
                "root_id": "s1",
                "span_count": 3,
                "error_count": 2,
                "slowest_service": "db",
            },
        )

    def test_slowest_service_tie_break_ascending(self):
        spans = [
            {"id": "s1", "parent": None, "service": "gateway", "duration_ms": 200.0, "error": False},
            {"id": "s2", "parent": "s1", "service": "auth", "duration_ms": 200.0, "error": False},
            {"id": "s3", "parent": "s1", "service": "db", "duration_ms": 100.0, "error": False},
        ]
        self.assertEqual(practice.build_trace_summary(spans)["slowest_service"], "auth")

    def test_missing_root_span(self):
        spans = [
            {"id": "s2", "parent": "s1", "service": "worker", "duration_ms": 25.0, "error": False},
        ]
        self.assertEqual(
            practice.build_trace_summary(spans),
            {
                "root_id": None,
                "span_count": 1,
                "error_count": 0,
                "slowest_service": "worker",
            },
        )


class ComputeErrorBudget(unittest.TestCase):
    def test_within_budget(self):
        self.assertEqual(
            practice.compute_error_budget(10000, 5, 99.9),
            {
                "sli_pct": 99.95,
                "consumed_pct": 50.0,
                "remaining_errors": 5.0,
                "exhausted": False,
            },
        )

    def test_exhausted_budget(self):
        self.assertEqual(
            practice.compute_error_budget(10000, 12, 99.9),
            {
                "sli_pct": 99.88,
                "consumed_pct": 120.0,
                "remaining_errors": -2.0,
                "exhausted": True,
            },
        )

    def test_zero_bad_requests(self):
        self.assertEqual(
            practice.compute_error_budget(1000, 0, 99.5),
            {
                "sli_pct": 100.0,
                "consumed_pct": 0.0,
                "remaining_errors": 5.0,
                "exhausted": False,
            },
        )

    def test_invalid_inputs_raise(self):
        for args in [
            (0, 0, 99.9),
            (-10, 0, 99.9),
            (100, -1, 99.9),
            (100, 101, 99.9),
            (100, 1, 0),
            (100, 1, 100),
            (100, 1, 105),
        ]:
            with self.assertRaises(ValueError, msg=str(args)):
                practice.compute_error_budget(*args)


class BurnRateAlert(unittest.TestCase):
    def test_fires_when_both_windows_breach(self):
        self.assertEqual(
            practice.burn_rate_alert(0.02, 0.0144, 99.9),
            {"alert": True, "short_burn": 20.0, "long_burn": 14.4},
        )

    def test_suppresses_short_spike_only(self):
        self.assertEqual(
            practice.burn_rate_alert(0.02, 0.005, 99.9),
            {"alert": False, "short_burn": 20.0, "long_burn": 5.0},
        )

    def test_suppresses_long_only_and_healthy(self):
        self.assertEqual(
            practice.burn_rate_alert(0.005, 0.02, 99.9),
            {"alert": False, "short_burn": 5.0, "long_burn": 20.0},
        )
        self.assertEqual(
            practice.burn_rate_alert(0.001, 0.001, 99.9),
            {"alert": False, "short_burn": 1.0, "long_burn": 1.0},
        )

    def test_custom_threshold(self):
        self.assertEqual(
            practice.burn_rate_alert(0.006, 0.006, 99.9, threshold=6.0),
            {"alert": True, "short_burn": 6.0, "long_burn": 6.0},
        )

    def test_invalid_inputs_raise(self):
        for args in [
            (-0.01, 0.01, 99.9),
            (0.01, -0.01, 99.9),
            (0.01, 0.01, 0),
            (0.01, 0.01, 100),
        ]:
            with self.assertRaises(ValueError, msg=str(args)):
                practice.burn_rate_alert(*args)


if __name__ == "__main__":
    unittest.main()
