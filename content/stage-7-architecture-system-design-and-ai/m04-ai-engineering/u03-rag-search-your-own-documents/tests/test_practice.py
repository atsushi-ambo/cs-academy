import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ChunkText(unittest.TestCase):
    def test_overlapping_and_non_overlapping_chunks(self):
        self.assertEqual(practice.chunk_text("abcdef", 4, 1), ["abcd", "def"])
        self.assertEqual(practice.chunk_text("abcdef", 3, 0), ["abc", "def"])
        self.assertEqual(practice.chunk_text("hi", 5, 2), ["hi"])
        self.assertEqual(practice.chunk_text("", 4, 1), [])

    def test_invalid_settings_raise(self):
        for size, overlap in ((0, 0), (-3, 0), (4, -1), (4, 4), (4, 6)):
            with self.subTest(size=size, overlap=overlap):
                with self.assertRaisesRegex(ValueError, "^invalid chunk settings$"):
                    practice.chunk_text("hello", size, overlap)


class CosineSimilarity(unittest.TestCase):
    def test_parallel_orthogonal_opposite_and_zero_vectors(self):
        self.assertAlmostEqual(practice.cosine_similarity([1.0, 2.0], [2.0, 4.0]), 1.0, places=6)
        self.assertAlmostEqual(practice.cosine_similarity([1.0, 0.0], [0.0, 3.0]), 0.0, places=6)
        self.assertAlmostEqual(practice.cosine_similarity([1.0, 0.0], [-2.0, 0.0]), -1.0, places=6)
        self.assertEqual(practice.cosine_similarity([0.0, 0.0], [1.0, 2.0]), 0.0)

    def test_incompatible_vectors_raise(self):
        for a, b in (([], []), ([1.0], [1.0, 2.0])):
            with self.subTest(a=a, b=b):
                with self.assertRaisesRegex(ValueError, "^incompatible vectors$"):
                    practice.cosine_similarity(a, b)


class RetrieveTopK(unittest.TestCase):
    def test_ranks_filters_and_breaks_ties(self):
        docs = [
            {"id": "d2", "text": "Two", "vector": [1.0, 0.0]},
            {"id": "d1", "text": "One", "vector": [1.0, 0.0]},
            {"id": "d3", "text": "Three", "vector": [0.0, 1.0]},
        ]
        snapshot = [dict(d) for d in docs]
        result = practice.retrieve_top_k([1.0, 0.0], docs, 2, min_score=0.5)
        self.assertEqual([r["id"] for r in result], ["d1", "d2"])
        self.assertAlmostEqual(result[0]["score"], 1.0, places=6)
        self.assertEqual(docs, snapshot)

    def test_zero_k_and_high_threshold_return_empty(self):
        docs = [{"id": "d1", "text": "One", "vector": [0.5, 0.5]}]
        self.assertEqual(practice.retrieve_top_k([1.0, 0.0], docs, 0), [])
        self.assertEqual(practice.retrieve_top_k([1.0, 0.0], docs, 3, min_score=0.95), [])


class BuildGroundedPrompt(unittest.TestCase):
    def test_builds_cited_prompt(self):
        matches = [
            {"id": "doc-1", "text": "Returns are free."},
            {"id": "doc-2", "text": "Keep the receipt."},
        ]
        expected = (
            "Context:\n"
            "[doc-1] Returns are free.\n"
            "[doc-2] Keep the receipt.\n"
            "Question: How do returns work?\n"
            "Answer using only the context above and cite IDs in brackets."
        )
        self.assertEqual(practice.build_grounded_prompt("How do returns work?", matches), expected)

    def test_abstains_when_no_matches(self):
        self.assertEqual(
            practice.build_grounded_prompt("Who won?", []),
            "I do not have enough context to answer.",
        )
