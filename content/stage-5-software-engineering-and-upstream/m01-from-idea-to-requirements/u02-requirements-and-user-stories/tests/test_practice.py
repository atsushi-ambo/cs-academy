import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    return runpy.run_path(str(PRACTICE))[name]


class FindVagueWordsTests(unittest.TestCase):
    def test_detects_case_and_punctuation(self):
        fn = load("find_vague_words")
        vague = ["fast", "easy", "scalable"]
        self.assertEqual(fn("Search must be FAST, and easy!", vague), ["easy", "fast"])

    def test_deduplicates_and_handles_clean_text(self):
        fn = load("find_vague_words")
        self.assertEqual(fn("Fast and fast.", ["fast"]), ["fast"])
        self.assertEqual(fn("Respond within 200 ms.", ["fast", "easy"]), [])


class ValidAcceptanceCriteriaTests(unittest.TestCase):
    def test_valid_and_empty(self):
        fn = load("valid_acceptance_criteria")
        self.assertTrue(fn(["Given a cart, When I pay, Then an order is created."]))
        self.assertFalse(fn([]))

    def test_order_and_case_insensitivity(self):
        fn = load("valid_acceptance_criteria")
        self.assertTrue(fn(["GIVEN x WHEN y THEN z"]))
        self.assertFalse(fn(["Then z, When y, Given x"]))
        self.assertFalse(fn(["Given x, When y"]))


class ReadyStoriesTests(unittest.TestCase):
    def test_filters_ready_stories(self):
        fn = load("ready_stories")
        stories = [
            {
                "id": "US-1",
                "role": "reader",
                "goal": "renew a loan",
                "benefit": "avoid fines",
                "criteria": ["Given an active loan, When renewed, Then due date adds 14 days."],
            },
            {
                "id": "US-2",
                "role": "reader",
                "goal": "fast search",
                "benefit": "save time",
                "criteria": ["Given a catalog, When I search, Then books appear."],
            },
            {
                "id": "US-3",
                "role": "reader",
                "goal": "view history",
                "benefit": "",
                "criteria": ["Given a login, When I open history, Then loans appear."],
            },
            {
                "id": "US-4",
                "role": "admin",
                "goal": "export CSV",
                "benefit": "audit loans",
                "criteria": ["When I click export, Then a file downloads."],
            },
        ]
        self.assertEqual(fn(stories, ["fast", "easy"]), ["US-1"])


if __name__ == "__main__":
    unittest.main()
