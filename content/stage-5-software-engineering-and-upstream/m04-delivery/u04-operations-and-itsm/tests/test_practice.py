import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    return runpy.run_path(str(PRACTICE))[name]


class IncidentPriorityTests(unittest.TestCase):
    def test_matrix_and_validation(self):
        fn = load("incident_priority")
        self.assertEqual(fn("high", "high"), "P1")
        self.assertEqual(fn("high", "medium"), "P2")
        self.assertEqual(fn("medium", "medium"), "P3")
        self.assertEqual(fn("low", "medium"), "P3")
        self.assertEqual(fn("low", "low"), "P4")
        with self.assertRaises(ValueError):
            fn("critical", "high")


class IncidentMetricsTests(unittest.TestCase):
    def test_mttr_and_sla_breaches(self):
        fn = load("incident_metrics")
        sla = {"P1": 60, "P2": 240}
        incidents = [
            {"id": "INC-2", "priority": "P1", "detected_min": 10, "resolved_min": 80},
            {"id": "INC-1", "priority": "P1", "detected_min": 0, "resolved_min": 60},
            {"id": "INC-3", "priority": "P2", "detected_min": 5, "resolved_min": 65},
        ]
        self.assertEqual(fn(incidents, sla), {"mttr": 63.33, "breached_ids": ["INC-2"]})
        self.assertEqual(fn([], sla), {"mttr": 0.0, "breached_ids": []})


class ApprovedChangesTests(unittest.TestCase):
    def test_freeze_and_review_rules(self):
        fn = load("approved_changes")
        changes = [
            {"id": "C1", "kind": "standard", "reviewed": False},
            {"id": "C2", "kind": "normal", "reviewed": False},
            {"id": "C3", "kind": "normal", "reviewed": True},
            {"id": "C4", "kind": "emergency", "reviewed": False},
        ]
        self.assertEqual(fn(changes, False), ["C1", "C3", "C4"])
        self.assertEqual(fn(changes, True), ["C4"])


if __name__ == "__main__":
    unittest.main()
