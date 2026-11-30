import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    setup = PRACTICE.with_name(name + "_setup.py")
    namespace = runpy.run_path(str(setup)) if setup.is_file() else {}
    return runpy.run_path(str(PRACTICE), init_globals=namespace)[name]


class ActionableNoteTests(unittest.TestCase):
    def test_requires_each_field(self):
        is_ready = load("actionable_note")
        note = {"location": "disk.py:4", "evidence": "90 fails", "request": "Include 90"}
        self.assertIs(is_ready(note), True)
        for field in note:
            blank = note.copy()
            blank[field] = "  \t\n"
            self.assertIs(is_ready(blank), False)
            del blank[field]
            self.assertIs(is_ready(blank), False)

    def test_whitespace_extra_fields_and_no_mutation(self):
        is_ready = load("actionable_note")
        note = {"location": " disk.py:4 ", "evidence": "90 fails",
                "request": "Include 90", "author": "reviewer"}
        original = note.copy()
        self.assertIs(is_ready(note), True)
        self.assertEqual(note, original)
        self.assertIs(is_ready({}), False)


class OpenBlockersTests(unittest.TestCase):
    def test_each_condition_and_order(self):
        blockers = load("open_blockers")
        findings = [("z", "blocker", "confirmed", "open"),
                    ("b", "blocker", "confirmed", "resolved"),
                    ("c", "suggestion", "confirmed", "open"),
                    ("d", "blocker", "unchecked", "open"),
                    ("e", "blocker", "rejected", "open"),
                    ("a", "blocker", "confirmed", "open")]
        original = findings[:]
        self.assertEqual(blockers(findings), ["z", "a"])
        self.assertEqual(findings, original)

    def test_no_confirmed_open_blocker(self):
        blockers = load("open_blockers")
        self.assertEqual(blockers([]), [])
        self.assertEqual(blockers([("d", "blocker", "unchecked", "open")]), [])


class ReviewStatusTests(unittest.TestCase):
    def test_confirmed_blocker_takes_priority(self):
        status = load("review_status")
        findings = [("a", "suggestion", "unchecked", "open"),
                    ("b", "blocker", "confirmed", "open")]
        self.assertEqual(status(findings), "changes requested")
        self.assertEqual(status(findings[::-1]), "changes requested")
        self.assertEqual(findings, [("a", "suggestion", "unchecked", "open"),
                                    ("b", "blocker", "confirmed", "open")])

    def test_unchecked_claim_needs_verification(self):
        status = load("review_status")
        for severity in ("blocker", "suggestion"):
            self.assertEqual(status([("r", severity, "unchecked", "open")]), "verify claims")

    def test_human_can_approve_when_no_action_remains(self):
        status = load("review_status")
        findings = [("a", "blocker", "confirmed", "resolved"),
                    ("b", "blocker", "unchecked", "resolved"),
                    ("c", "blocker", "rejected", "open"),
                    ("d", "suggestion", "confirmed", "open")]
        self.assertEqual(status(findings), "ready for approval")
        self.assertEqual(status([]), "ready for approval")


if __name__ == "__main__":
    unittest.main()
