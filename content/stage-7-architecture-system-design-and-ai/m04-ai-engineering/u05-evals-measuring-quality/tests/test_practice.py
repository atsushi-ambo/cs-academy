import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class GradeCase(unittest.TestCase):
    def test_exact_contains_and_json_keys(self):
        self.assertTrue(practice.grade_case("  OK \n", {"kind": "exact", "expected": "OK"}))
        self.assertFalse(practice.grade_case("OK!", {"kind": "exact", "expected": "OK"}))
        self.assertTrue(practice.grade_case("Status: Ready", {"kind": "contains", "expected": "ready"}))
        self.assertFalse(practice.grade_case("Status: Pending", {"kind": "contains", "expected": "ready"}))
        self.assertTrue(
            practice.grade_case('{"id": 1, "ok": true}', {"kind": "json_keys", "required": ["id", "ok"]})
        )
        self.assertFalse(practice.grade_case('{"id": 1}', {"kind": "json_keys", "required": ["id", "ok"]}))
        self.assertFalse(practice.grade_case("[1, 2]", {"kind": "json_keys", "required": ["id"]}))
        self.assertFalse(practice.grade_case("not json", {"kind": "json_keys", "required": ["id"]}))

    def test_unknown_kind_raises(self):
        with self.assertRaisesRegex(ValueError, "^unknown grader kind$"):
            practice.grade_case("hi", {"kind": "regex"})


class ClassificationMetrics(unittest.TestCase):
    def test_standard_and_zero_denominator_cases(self):
        self.assertEqual(
            practice.classification_metrics([True, True, False, False], [True, False, True, False]),
            {"precision": 0.5, "recall": 0.5, "pass_rate": 0.5},
        )
        self.assertEqual(
            practice.classification_metrics([False, False], [False, True]),
            {"precision": 0.0, "recall": 0.0, "pass_rate": 0.5},
        )
        self.assertEqual(
            practice.classification_metrics([], []),
            {"precision": 0.0, "recall": 0.0, "pass_rate": 0.0},
        )

    def test_length_mismatch_raises(self):
        with self.assertRaisesRegex(ValueError, "^length mismatch$"):
            practice.classification_metrics([True], [True, False])


class CompareVersions(unittest.TestCase):
    def test_reports_sorted_regressions_and_improvements(self):
        base = {"c3": True, "c1": True, "c2": False, "c4": False}
        cand = {"c3": False, "c1": False, "c2": True, "c4": False}
        self.assertEqual(
            practice.compare_versions(base, cand),
            {"regressions": ["c1", "c3"], "improvements": ["c2"], "net_change": -1},
        )

    def test_mismatched_keys_raises(self):
        with self.assertRaisesRegex(ValueError, "^mismatched cases$"):
            practice.compare_versions({"a": True}, {"b": True})


class ParseJudgeVerdict(unittest.TestCase):
    def test_valid_pass_and_fail_verdicts(self):
        self.assertEqual(
            practice.parse_judge_verdict('{"score": 5, "reason": "Accurate and concise."}'),
            {"valid": True, "passed": True, "score": 5},
        )
        self.assertEqual(
            practice.parse_judge_verdict('{"score": 3, "reason": "Missed citation."}', min_score=4),
            {"valid": True, "passed": False, "score": 3},
        )

    def test_invalid_payloads_fail_closed(self):
        bad_inputs = [
            "not json",
            '["score", 5]',
            '{"score": true, "reason": "bool trap"}',
            '{"score": 6, "reason": "out of range"}',
            '{"score": 0, "reason": "too low"}',
            '{"score": 4, "reason": "   "}',
            '{"score": 4}',
        ]
        for raw in bad_inputs:
            with self.subTest(raw=raw):
                self.assertEqual(
                    practice.parse_judge_verdict(raw),
                    {"valid": False, "passed": False, "score": None},
                )
