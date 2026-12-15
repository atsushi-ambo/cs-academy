import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class DeduplicateExact(unittest.TestCase):
    def test_removes_canonical_duplicates_and_empty_rows(self):
        records = [
            {"id": "r1", "text": "  Reset   API key  "},
            {"id": "r2", "text": "reset api key"},
            {"id": "r3", "text": "   \n\t  "},
            {"id": "r4", "text": "Rotate DB password"},
        ]
        kept = practice.deduplicate_exact(records)
        self.assertEqual([r["id"] for r in kept], ["r1", "r4"])


class FilterQualityRecords(unittest.TestCase):
    def test_filters_short_low_alpha_and_repetitive_rows(self):
        records = [
            {"id": "good", "text": "Rotate production API keys every 90 days."},
            {"id": "short", "text": "too short"},
            {"id": "noisy", "text": "1234567890 --- === ### !!! 9876543210"},
            {"id": "spam", "text": "buy now please\nbuy now please\nbuy now please"},
        ]
        kept = practice.filter_quality_records(
            records, min_chars=20, min_alpha_ratio=0.5, max_dup_line_ratio=0.5
        )
        self.assertEqual([r["id"] for r in kept], ["good"])

    def test_rejects_invalid_thresholds(self):
        with self.assertRaisesRegex(ValueError, "^invalid quality thresholds$"):
            practice.filter_quality_records([], min_chars=-1)
        with self.assertRaisesRegex(ValueError, "^invalid quality thresholds$"):
            practice.filter_quality_records([], min_alpha_ratio=1.2)


class DetectEvalLeakage(unittest.TestCase):
    def test_detects_exact_and_ngram_containment_leaks(self):
        train = [
            "Configure TLS certificates for internal microservices",
            "Rotate database credentials before quarterly audit",
        ]
        evals = [
            "  configure tls certificates for internal microservices  ",
            "How to rotate database credentials before quarterly audit safely",
            "Completely unrelated onboarding checklist question",
        ]
        leaks = practice.detect_eval_leakage(train, evals, ngram_size=3, min_containment=0.5)
        self.assertEqual(len(leaks), 2)
        self.assertEqual(leaks[0]["eval_index"], 0)
        self.assertEqual(leaks[0]["kind"], "exact")
        self.assertEqual(leaks[0]["containment"], 1.0)
        self.assertEqual(leaks[1]["eval_index"], 1)
        self.assertEqual(leaks[1]["kind"], "ngram")
        self.assertGreaterEqual(leaks[1]["containment"], 0.5)

    def test_rejects_invalid_leakage_parameters(self):
        with self.assertRaisesRegex(ValueError, "^invalid leakage parameters$"):
            practice.detect_eval_leakage([], [], ngram_size=0)
        with self.assertRaisesRegex(ValueError, "^invalid leakage parameters$"):
            practice.detect_eval_leakage([], [], min_containment=0.0)
