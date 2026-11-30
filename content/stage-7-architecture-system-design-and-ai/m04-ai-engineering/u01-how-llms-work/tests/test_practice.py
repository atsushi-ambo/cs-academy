import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class CountTokens(unittest.TestCase):
    def test_repeated_whitespace(self):
        self.assertEqual(practice.count_tokens("  east\tzone\nready "), 3)

    def test_blank_and_empty(self):
        self.assertEqual(practice.count_tokens(" \n\t "), 0)
        self.assertEqual(practice.count_tokens(""), 0)

    def test_punctuation_stays_with_text(self):
        self.assertEqual(practice.count_tokens("! ready,now"), 2)


class ChooseNext(unittest.TestCase):
    def test_later_larger_score(self):
        self.assertEqual(practice.choose_next({"a": 2, "b": 9, "c": 8}), "b")

    def test_three_way_tie_keeps_first_in_order(self):
        scores = {"z": 0, "a": 0, "b": 0}
        self.assertEqual(practice.choose_next(scores), "z")
        self.assertEqual(list(scores), ["z", "a", "b"])

    def test_empty_has_no_candidate(self):
        self.assertIsNone(practice.choose_next({}))

    def test_empty_string_can_be_the_winning_token(self):
        self.assertEqual(practice.choose_next({"end": 2, "": 5}), "")


class FitHistory(unittest.TestCase):
    def test_exact_fit_preserves_order_and_input(self):
        lines = ["old detail", "disk full", "page ops"]
        fitted = practice.fit_history(lines, 4)
        self.assertEqual(fitted, ["disk full", "page ops"])
        self.assertEqual(lines, ["old detail", "disk full", "page ops"])

    def test_no_gaps_and_oversize_newest(self):
        self.assertEqual(practice.fit_history(["old", "too many words", "new"], 2), ["new"])
        self.assertEqual(practice.fit_history(["old", "too many words"], 2), [])

    def test_zero_and_empty(self):
        self.assertEqual(practice.fit_history(["log"], 0), [])
        self.assertEqual(practice.fit_history([], 8), [])
        self.assertEqual(practice.fit_history(["disk", "full"], 12), ["disk", "full"])


class Complete(unittest.TestCase):
    def test_context_limit_and_sequential_lookup(self):
        scores = {"west": {"disk": 6}, "disk": {"ok": 3, "full": 7}, "full": {"now": 2}}
        self.assertEqual(practice.complete("ping   west", scores, 4, 9), ["disk", "full"])
        self.assertEqual(scores, {"west": {"disk": 6}, "disk": {"ok": 3, "full": 7}, "full": {"now": 2}})

    def test_reply_limit_and_tie(self):
        scores = {"site": {"z": 4, "a": 4}, "z": {"done": 9}}
        self.assertEqual(practice.complete("site", scores, 10, 1), ["z"])
        self.assertEqual(practice.complete("site", scores, 10, 0), [])

    def test_no_room_or_no_row(self):
        scores = {"up": {"done": 1}}
        self.assertEqual(practice.complete("is up", scores, 2, 4), [])
        self.assertEqual(practice.complete("is up", scores, 1, 4), [])
        self.assertEqual(practice.complete("up", scores, 10, 4), ["done"])
        self.assertEqual(practice.complete("unknown", scores, 10, 4), [])

    def test_blank_prompt_uses_start_row(self):
        scores = {"": {"ready": 1}, "ready": {}}
        self.assertEqual(practice.complete("   ", scores, 5, 5), ["ready"])
        self.assertEqual(practice.complete("", scores, 0, 5), [])
