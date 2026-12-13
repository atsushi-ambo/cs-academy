import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    return runpy.run_path(str(PRACTICE))[name]


class MissingSectionsTests(unittest.TestCase):
    def test_case_insensitive_heading_check(self):
        fn = load("missing_sections")
        doc = "# Title\n## context\nText\n## Goals\n## Risks\n"
        req = ["Context", "Goals", "Non-Goals", "Alternatives", "Risks"]
        self.assertEqual(fn(doc, req), ["Non-Goals", "Alternatives"])


class RankAlternativesTests(unittest.TestCase):
    def test_ranking_and_tie_break(self):
        fn = load("rank_alternatives")
        weights = {"simplicity": 3, "speed": 2}
        alts = {
            "zebra": {"simplicity": 4, "speed": 4},
            "alpha": {"simplicity": 4, "speed": 4},
            "beta": {"simplicity": 5, "speed": 5},
        }
        self.assertEqual(fn(weights, alts), [("beta", 25), ("alpha", 20), ("zebra", 20)])


class ReviewBlockersTests(unittest.TestCase):
    def test_detects_conflicts_and_unmitigated_high_risks(self):
        fn = load("review_blockers")
        goals = ["csv_export", "search"]
        non_goals = ["mobile_app", "csv_export"]
        risks = [
            {"name": "lock_timeout", "severity": "high", "mitigation": ""},
            {"name": "slow_ui", "severity": "high", "mitigation": "add cache"},
            {"name": "copy_typo", "severity": "low", "mitigation": ""},
        ]
        self.assertEqual(
            fn(goals, non_goals, risks),
            {"scope_conflicts": ["csv_export"], "unmitigated_high_risks": ["lock_timeout"]},
        )


if __name__ == "__main__":
    unittest.main()
