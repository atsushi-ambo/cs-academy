import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ComputeIncidentMetrics(unittest.TestCase):
    def test_valid_timeline(self):
        self.assertEqual(
            practice.compute_incident_metrics(10, 14, 22, 40),
            {"ttd": 4, "ttm": 12, "mttr": 30},
        )
        self.assertEqual(
            practice.compute_incident_metrics(0, 0, 0, 0),
            {"ttd": 0, "ttm": 0, "mttr": 0},
        )

    def test_invalid_timeline(self):
        for args in ((-1, 0, 1, 2), (10, 9, 12, 15), (10, 12, 11, 15), (10, 12, 15, 14)):
            with self.subTest(args=args), self.assertRaisesRegex(ValueError, "^invalid timeline$"):
                practice.compute_incident_metrics(*args)


class SummarizeBlastRadius(unittest.TestCase):
    def test_counts_errors_tenants_and_tie_breaks_endpoint(self):
        reqs = [
            {"endpoint": "/tickets", "status": 500, "tenant": "globex"},
            {"endpoint": "/auth", "status": 503, "tenant": "acme"},
            {"endpoint": "/tickets", "status": 201, "tenant": "acme"},
            {"endpoint": "/healthz", "status": 200, "tenant": "internal"},
        ]
        self.assertEqual(
            practice.summarize_blast_radius(reqs),
            {
                "total": 4,
                "errors": 2,
                "error_rate_pct": 50.0,
                "affected_tenants": ["acme", "globex"],
                "top_failing_endpoint": "/auth",
            },
        )

    def test_no_errors_and_empty(self):
        self.assertEqual(
            practice.summarize_blast_radius([]),
            {
                "total": 0,
                "errors": 0,
                "error_rate_pct": 0.0,
                "affected_tenants": [],
                "top_failing_endpoint": None,
            },
        )


class AuditPostmortem(unittest.TestCase):
    def test_valid_blameless_postmortem(self):
        doc = {
            "summary": "Elevated 500s on /tickets after prompt rollout.",
            "impact": "12% error rate for 18 minutes across 2 tenants.",
            "timeline": [(0, "Deploy started"), (6, "Burn-rate alert paged"), (18, "Rollback complete")],
            "root_cause": "Missing CI eval check allowed malformed JSON output.",
            "action_items": [
                {"owner": "alice", "due_date": "2026-05-01", "priority": "P0"},
            ],
        }
        self.assertEqual(practice.audit_postmortem(doc), [])

    def test_flags_all_issues(self):
        doc = {
            "summary": " ",
            "impact": "",
            "timeline": [(10, "Later"), (5, "Earlier")],
            "root_cause": "Caused by a careless deploy.",
            "action_items": [{"owner": "bob", "due_date": "2026-05-01", "priority": "P9"}],
        }
        self.assertEqual(
            practice.audit_postmortem(doc),
            [
                "blameful_root_cause",
                "invalid_action_items",
                "invalid_timeline",
                "missing_impact",
                "missing_summary",
            ],
        )
