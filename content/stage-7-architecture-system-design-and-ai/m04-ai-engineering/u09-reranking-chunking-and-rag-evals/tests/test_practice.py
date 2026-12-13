import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ChunkBySentences(unittest.TestCase):
    def test_packs_sentences_with_and_without_overlap(self):
        text = "One. Two. Three. Four."
        self.assertEqual(
            practice.chunk_by_sentences(text, 10, overlap_sentences=0),
            ["One. Two.", "Three.", "Four."],
        )
        self.assertEqual(
            practice.chunk_by_sentences(text, 10, overlap_sentences=1),
            ["One. Two.", "Two.", "Three.", "Four."],
        )
        self.assertEqual(
            practice.chunk_by_sentences("Short. Verylongsentencehere. End.", 10, 0),
            ["Short.", "Verylongsentencehere.", "End."],
        )
        self.assertEqual(practice.chunk_by_sentences("   ", 20, 0), [])

    def test_invalid_settings_raise(self):
        for max_chars, overlap in ((0, 0), (-5, 0), (20, -1)):
            with self.subTest(max_chars=max_chars, overlap=overlap):
                with self.assertRaisesRegex(ValueError, "^invalid chunk settings$"):
                    practice.chunk_by_sentences("Hello.", max_chars, overlap)


class RecallAtK(unittest.TestCase):
    def test_computes_deduplicated_recall(self):
        self.assertAlmostEqual(
            practice.recall_at_k(["d2", "d1", "d2", "d3"], ["d1", "d3"], 3), 0.5, places=6
        )
        self.assertAlmostEqual(
            practice.recall_at_k(["d1", "d3"], ["d1", "d3"], 2), 1.0, places=6
        )
        self.assertEqual(practice.recall_at_k(["d1"], [], 2), 0.0)
        self.assertEqual(practice.recall_at_k(["d1"], ["d1"], 0), 0.0)

    def test_negative_k_raises(self):
        with self.assertRaisesRegex(ValueError, "^invalid k$"):
            practice.recall_at_k(["d1"], ["d1"], -1)


class MeanReciprocalRank(unittest.TestCase):
    def test_computes_mrr_with_hits_and_misses(self):
        runs = [
            {"retrieved": ["d9", "d2", "d3"], "relevant": ["d2", "d3"]},
            {"retrieved": ["d1", "d4"], "relevant": ["d1"]},
            {"retrieved": ["d7", "d8"], "relevant": ["d9"]},
        ]
        self.assertAlmostEqual(practice.mean_reciprocal_rank(runs), (0.5 + 1.0 + 0.0) / 3, places=6)
        self.assertEqual(practice.mean_reciprocal_rank([]), 0.0)
