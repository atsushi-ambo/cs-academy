import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ParseUnitSection(unittest.TestCase):
    def test_extracts_target_section(self):
        lines = [
            "# Notes API unit",
            "[Unit]",
            "Description=Notes API",
            "",
            "[Service]",
            "; run as non-root",
            "User=notes",
            "Environment=APP_ENV=prod",
            "ExecStart=/usr/bin/python3 app.py",
            "[Install]",
            "WantedBy=multi-user.target",
        ]
        self.assertEqual(
            practice.parse_unit_section(lines, "Service"),
            {
                "User": "notes",
                "Environment": "APP_ENV=prod",
                "ExecStart": "/usr/bin/python3 app.py",
            },
        )

    def test_missing_section_returns_empty(self):
        self.assertEqual(practice.parse_unit_section(["[Unit]", "After=network.target"], "Service"), {})


class FilterJournal(unittest.TestCase):
    def test_filters_by_unit_and_severity(self):
        entries = [
            {"unit": "api.service", "priority": 6, "message": "started"},
            {"unit": "api.service", "priority": 3, "message": "db timeout"},
            {"unit": "db.service", "priority": 2, "message": "disk full"},
            {"unit": "api.service", "priority": 2, "message": "oom killed"},
        ]
        self.assertEqual(
            practice.filter_journal(entries, "api.service", 3),
            ["db timeout", "oom killed"],
        )

    def test_no_matches(self):
        entries = [{"unit": "api.service", "priority": 7, "message": "trace"}]
        self.assertEqual(practice.filter_journal(entries, "api.service", 3), [])


class ServiceHealth(unittest.TestCase):
    def test_healthy_and_degraded(self):
        self.assertEqual(practice.service_health("active", "running", 0, 5), "healthy")
        self.assertEqual(practice.service_health("active", "running", 2, 5), "degraded")

    def test_crashloop_takes_priority(self):
        self.assertEqual(practice.service_health("active", "running", 5, 5), "crashloop")
        self.assertEqual(practice.service_health("activating", "auto-restart", 7, 5), "crashloop")

    def test_down(self):
        self.assertEqual(practice.service_health("failed", "failed", 1, 5), "down")
        self.assertEqual(practice.service_health("inactive", "dead", 0, 5), "down")
