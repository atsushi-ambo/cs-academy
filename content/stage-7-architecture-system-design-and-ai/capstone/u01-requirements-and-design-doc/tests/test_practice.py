import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ValidateDesignDoc(unittest.TestCase):
    def test_valid_doc(self):
        doc = {
            "title": "Ticket Triage v1",
            "context": "Manual tagging takes 2 hours per shift.",
            "goals": ["Auto-tag tickets"],
            "non_goals": ["Multi-region failover"],
            "slo": "99.9% monthly availability",
            "tradeoffs": ["SQLite chosen for simplicity over Postgres"],
        }
        original = dict(doc)
        self.assertEqual(practice.validate_design_doc(doc), [])
        self.assertEqual(doc, original)

    def test_missing_and_blank_sections(self):
        doc = {
            "title": "   ",
            "context": "ok",
            "goals": ["ok", "  "],
            "non_goals": [],
            "slo": 99.9,
        }
        self.assertEqual(
            practice.validate_design_doc(doc),
            ["title", "goals", "non_goals", "slo", "tradeoffs"],
        )


class ErrorBudgetMinutes(unittest.TestCase):
    def test_standard_slos(self):
        self.assertEqual(practice.error_budget_minutes(99.9, 30), 43.2)
        self.assertEqual(practice.error_budget_minutes(99.99, 30), 4.32)
        self.assertEqual(practice.error_budget_minutes(100, 7), 0.0)

    def test_invalid_inputs(self):
        for pct, days in ((0, 30), (-1, 30), (100.1, 30), (99.9, 0), (99.9, -5)):
            with self.subTest(pct=pct, days=days), self.assertRaisesRegex(ValueError, "^invalid slo$"):
                practice.error_budget_minutes(pct, days)


class ScoreArchitectureOptions(unittest.TestCase):
    def test_ranks_descending_and_breaks_ties_by_name(self):
        weights = {"simplicity": 3, "scale": 2}
        options = {
            "postgres": {"simplicity": 3, "scale": 5},
            "sqlite": {"simplicity": 5, "scale": 2},
            "custom": {"simplicity": 1, "scale": 4},
        }
        self.assertEqual(
            practice.score_architecture_options(options, weights),
            [("postgres", 19), ("sqlite", 19), ("custom", 11)],
        )

    def test_missing_criterion_defaults_to_zero(self):
        weights = {"simplicity": 2, "cost": 3}
        options = {"a": {"simplicity": 4}, "b": {"cost": 3}}
        self.assertEqual(
            practice.score_architecture_options(options, weights),
            [("b", 9), ("a", 8)],
        )
