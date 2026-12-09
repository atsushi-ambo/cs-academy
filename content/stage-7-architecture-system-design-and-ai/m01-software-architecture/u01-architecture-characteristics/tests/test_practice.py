import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class SeriesAvailability(unittest.TestCase):
    def test_multiplies_rates_without_mutating(self):
        rates = [0.99, 0.99, 0.995]
        self.assertAlmostEqual(practice.series_availability(rates), 0.9751995, places=6)
        self.assertEqual(rates, [0.99, 0.99, 0.995])

    def test_single_and_boundary_rates(self):
        self.assertAlmostEqual(practice.series_availability([1.0, 0.0]), 0.0, places=6)
        self.assertAlmostEqual(practice.series_availability([0.999]), 0.999, places=6)

    def test_rejects_empty_and_out_of_range(self):
        with self.assertRaisesRegex(ValueError, "^empty rates$"):
            practice.series_availability([])
        for bad in ([1.01], [-0.1], [0.99, 1.5]):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "^invalid rate$"):
                practice.series_availability(bad)


class PercentileLatency(unittest.TestCase):
    def test_nearest_rank_and_no_mutation(self):
        samples = [500, 12, 10, 14, 11, 13, 12, 11, 10, 12]
        self.assertEqual(practice.percentile_latency(samples, 50), 12)
        self.assertEqual(practice.percentile_latency(samples, 99), 500)
        self.assertEqual(practice.percentile_latency(samples, 100), 500)
        self.assertEqual(practice.percentile_latency(samples, 1), 10)
        self.assertEqual(samples, [500, 12, 10, 14, 11, 13, 12, 11, 10, 12])

    def test_rejects_invalid_inputs(self):
        with self.assertRaisesRegex(ValueError, "^empty samples$"):
            practice.percentile_latency([], 95)
        for bad_pct in (0, -5, 101):
            with self.subTest(pct=bad_pct), self.assertRaisesRegex(ValueError, "^invalid percentile$"):
                practice.percentile_latency([10, 20], bad_pct)


class ErrorBudgetMinutes(unittest.TestCase):
    def test_common_slas(self):
        self.assertAlmostEqual(practice.error_budget_minutes(99.9, 43200), 43.2, places=6)
        self.assertAlmostEqual(practice.error_budget_minutes(99.99, 43200), 4.32, places=6)
        self.assertAlmostEqual(practice.error_budget_minutes(100, 43200), 0.0, places=6)
        self.assertAlmostEqual(practice.error_budget_minutes(99.0, 0), 0.0, places=6)

    def test_rejects_invalid_inputs(self):
        for bad_sla in (-1, 100.1):
            with self.subTest(sla=bad_sla), self.assertRaisesRegex(ValueError, "^invalid sla$"):
                practice.error_budget_minutes(bad_sla, 60)
        with self.assertRaisesRegex(ValueError, "^invalid window$"):
            practice.error_budget_minutes(99.9, -10)


class SimulateCircuitBreaker(unittest.TestCase):
    def test_opens_after_consecutive_failures(self):
        events = ["ok", "fail", "ok", "fail", "fail", "ok", "fail"]
        result = practice.simulate_circuit_breaker(events, 2)
        self.assertEqual(
            result,
            {"executed": 5, "failed": 3, "short_circuited": 2, "state": "open"},
        )
        self.assertEqual(events, ["ok", "fail", "ok", "fail", "fail", "ok", "fail"])

    def test_stays_closed_when_streak_resets(self):
        events = ["fail", "ok", "fail", "ok"]
        self.assertEqual(
            practice.simulate_circuit_breaker(events, 2),
            {"executed": 4, "failed": 2, "short_circuited": 0, "state": "closed"},
        )

    def test_empty_and_invalid_threshold(self):
        self.assertEqual(
            practice.simulate_circuit_breaker([], 3),
            {"executed": 0, "failed": 0, "short_circuited": 0, "state": "closed"},
        )
        with self.assertRaisesRegex(ValueError, "^invalid threshold$"):
            practice.simulate_circuit_breaker(["ok"], 0)
