import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ValidateTalkTiming(unittest.TestCase):
    def test_balanced_talk(self):
        sections = [
            ("context", 40),
            ("architecture", 70),
            ("tradeoffs", 90),
            ("incident", 55),
            ("next_steps", 30),
        ]
        self.assertEqual(practice.validate_talk_timing(sections, 300), (True, 285, []))

    def test_empty_and_violations(self):
        self.assertEqual(
            practice.validate_talk_timing([], 300),
            (False, 0, ["empty_talk", "under_weighted_tradeoffs"]),
        )
        self.assertEqual(
            practice.validate_talk_timing([("context", 280), ("tradeoffs", 30), ("extra", 0)], 300),
            (False, 310, ["non_positive_duration", "over_time_limit", "under_weighted_tradeoffs"]),
        )


class FormatTradeoffCard(unittest.TestCase):
    def test_formats_cleanly(self):
        card = practice.format_tradeoff_card(
            " Primary store ",
            " SQLite ",
            " Postgres ",
            " Zero DB ops for v1 ",
            " Lower concurrent write throughput ",
            " Migrate above 50 writes/sec ",
        )
        self.assertEqual(
            card,
            "Decision: Primary store (SQLite over Postgres)\n"
            "Benefit: Zero DB ops for v1\n"
            "Cost: Lower concurrent write throughput\n"
            "Mitigation: Migrate above 50 writes/sec",
        )

    def test_rejects_blank_or_non_string(self):
        with self.assertRaisesRegex(ValueError, "^incomplete tradeoff$"):
            practice.format_tradeoff_card("DB", "SQLite", "Postgres", "fast", "   ", "migrate")
        with self.assertRaisesRegex(ValueError, "^incomplete tradeoff$"):
            practice.format_tradeoff_card("DB", "SQLite", None, "fast", "cost", "migrate")


class ScorePresentationDeck(unittest.TestCase):
    def test_valid_deck(self):
        slides = [
            {"title": "Context", "bullets": ["10k tickets/day", "99.9% SLO"], "seconds": 45},
            {"title": "Architecture", "bullets": ["API + SQLite + LLM"], "seconds": 65},
            {"title": "Trade-offs", "bullets": ["SQLite over Postgres", "Revisit at 50 QPS"], "seconds": 90},
            {"title": "Incident", "bullets": ["MTTR 18 min", "Added CI fallback test"], "seconds": 55},
            {"title": "Next", "bullets": ["Add canary rollout"], "seconds": 30},
        ]
        self.assertEqual(
            practice.score_presentation_deck(slides),
            {"ok": True, "total_seconds": 285, "issues": []},
        )

    def test_flags_count_density_and_timing(self):
        slides = [
            {
                "title": "Everything",
                "bullets": [
                    "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen",
                ],
                "seconds": 120,
            }
        ]
        self.assertEqual(
            practice.score_presentation_deck(slides),
            {"ok": False, "total_seconds": 120, "issues": ["dense_slide", "slide_count", "timing_out_of_range"]},
        )
