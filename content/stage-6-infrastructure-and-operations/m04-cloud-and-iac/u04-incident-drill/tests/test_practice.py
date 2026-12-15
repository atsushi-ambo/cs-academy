import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class DiagnosePod(unittest.TestCase):
    def test_all_diagnoses(self):
        self.assertEqual(
            practice.diagnose_pod({"waiting_reason": "ImagePullBackOff", "oom_killed": False, "ready": False}),
            "bad_image",
        )
        self.assertEqual(
            practice.diagnose_pod({"waiting_reason": "ErrImagePull", "oom_killed": False, "ready": False}),
            "bad_image",
        )
        self.assertEqual(
            practice.diagnose_pod({"waiting_reason": "CreateContainerConfigError", "oom_killed": False, "ready": False}),
            "missing_config",
        )
        self.assertEqual(
            practice.diagnose_pod({"waiting_reason": None, "oom_killed": True, "ready": False}),
            "oom_killed",
        )
        self.assertEqual(
            practice.diagnose_pod({"waiting_reason": None, "oom_killed": False, "ready": False}),
            "probe_failing",
        )
        self.assertEqual(
            practice.diagnose_pod({"waiting_reason": None, "oom_killed": False, "ready": True}),
            "healthy",
        )


class ChooseMitigation(unittest.TestCase):
    def test_mitigation_choices(self):
        self.assertEqual(practice.choose_mitigation("healthy", True), "monitor")
        self.assertEqual(practice.choose_mitigation("bad_image", True), "rollback")
        self.assertEqual(practice.choose_mitigation("oom_killed", False), "increase_memory_limit")
        self.assertEqual(practice.choose_mitigation("missing_config", False), "fix_config_and_redeploy")


class SummarizeIncident(unittest.TestCase):
    def test_resolved_incident(self):
        events = [
            (10, "alert", "5xx high"),
            (13, "alert", "p99 high"),
            (16, "action", "rollback"),
            (22, "resolved", "metrics ok"),
        ]
        self.assertEqual(
            practice.summarize_incident(events),
            {"duration_min": 12, "alert_count": 2, "mitigated": True},
        )

    def test_ongoing_and_empty(self):
        self.assertEqual(
            practice.summarize_incident([(5, "alert", "down")]),
            {"duration_min": None, "alert_count": 1, "mitigated": False},
        )
        self.assertEqual(
            practice.summarize_incident([]),
            {"duration_min": None, "alert_count": 0, "mitigated": False},
        )
