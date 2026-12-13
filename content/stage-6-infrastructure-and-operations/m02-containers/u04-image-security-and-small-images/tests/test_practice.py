import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class AuditImageSecurity(unittest.TestCase):
    def test_clean_image(self):
        insts = [
            ("FROM", "python:3.13-slim"),
            ("ENV", "APP_ENV=prod"),
            ("USER", "appuser"),
        ]
        self.assertEqual(practice.audit_image_security(insts), [])

    def test_flags_all_issues(self):
        insts = [
            ("FROM", "python:latest"),
            ("ARG", "DB_PASSWORD=123"),
            ("USER", "appuser"),
            ("USER", "root"),
        ]
        self.assertEqual(
            practice.audit_image_security(insts),
            ["runs_as_root", "secret_in_env", "unpinned_from"],
        )

    def test_digest_is_pinned(self):
        insts = [
            ("FROM", "python@sha256:abcdef123456"),
            ("USER", "10001"),
        ]
        self.assertEqual(practice.audit_image_security(insts), [])


class EstimateImageSize(unittest.TestCase):
    def test_counts_only_final_stage(self):
        stages = [
            {"name": "builder", "layers": [("base", 120), ("gcc", 200)]},
            {"name": "runtime", "layers": [("slim", 50), ("app", 12)]},
        ]
        self.assertEqual(practice.estimate_image_size(stages), 62)

    def test_empty(self):
        self.assertEqual(practice.estimate_image_size([]), 0)


class FilterBlockingCves(unittest.TestCase):
    def test_filters_and_sorts(self):
        vulns = [
            {"id": "CVE-2025-0003", "severity": "high", "fixed_version": "1.2"},
            {"id": "CVE-2025-0001", "severity": "CRITICAL", "fixed_version": None},
            {"id": "CVE-2025-0002", "severity": "LOW", "fixed_version": "2.0"},
        ]
        self.assertEqual(
            practice.filter_blocking_cves(vulns, ["HIGH", "CRITICAL"]),
            ["CVE-2025-0001", "CVE-2025-0003"],
        )
        self.assertEqual(
            practice.filter_blocking_cves(vulns, ["HIGH", "CRITICAL"], only_fixable=True),
            ["CVE-2025-0003"],
        )
