import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class Percentile(unittest.TestCase):
    def test_p50_p95_p99_without_mutating(self):
        data = [500, 10, 20, 30, 40, 50, 60, 70, 80, 90]
        snap = list(data)
        self.assertEqual(practice.percentile(data, 50), 50)
        self.assertEqual(practice.percentile(data, 90), 90)
        self.assertEqual(practice.percentile(data, 95), 500)
        self.assertEqual(data, snap)


class ErrorBudgetRemaining(unittest.TestCase):
    def test_positive_zero_and_negative(self):
        self.assertEqual(practice.error_budget_remaining(10000, 4, 0.999), 6.0)
        self.assertEqual(practice.error_budget_remaining(10000, 10, 0.999), 0.0)
        self.assertEqual(practice.error_budget_remaining(10000, 15, 0.999), -5.0)


class EvaluateAlert(unittest.TestCase):
    def test_states(self):
        self.assertEqual(practice.evaluate_alert([], 100, 2), "ok")
        self.assertEqual(practice.evaluate_alert([120, 150, 80], 100, 2), "ok")
        self.assertEqual(practice.evaluate_alert([80, 120], 100, 2), "pending")
        self.assertEqual(practice.evaluate_alert([80, 120, 130], 100, 2), "firing")
        self.assertEqual(practice.evaluate_alert([100, 100, 100], 100, 3), "firing")
