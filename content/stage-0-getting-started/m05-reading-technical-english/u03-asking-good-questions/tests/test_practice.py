import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RedactSecrets(unittest.TestCase):
    def test_redacts_matching_keys(self):
        text = "PORT=8080\nAPI_KEY=sk-123\n# comment\nPASSWORD=hunter2"
        expected = "PORT=8080\nAPI_KEY=[REDACTED]\n# comment\nPASSWORD=[REDACTED]"
        self.assertEqual(practice.redact_secrets(text, {"API_KEY", "PASSWORD"}), expected)

    def test_no_secrets(self):
        self.assertEqual(practice.redact_secrets("ENV=dev", {"TOKEN"}), "ENV=dev")


class FormatBugReport(unittest.TestCase):
    def test_standard_report(self):
        actual = practice.format_bug_report(
            "  Parse port  ",
            "int('')",
            "8000",
            "ValueError\n",
        )
        expected = (
            "## Goal\nParse port\n\n"
            "## Repro\nint('')\n\n"
            "## Expected\n8000\n\n"
            "## Actual\nValueError"
        )
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
