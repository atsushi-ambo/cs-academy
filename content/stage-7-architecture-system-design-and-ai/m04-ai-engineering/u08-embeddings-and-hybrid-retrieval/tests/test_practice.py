import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class TokenizeTerms(unittest.TestCase):
    def test_extracts_lowercased_alphanumeric_tokens(self):
        self.assertEqual(
            practice.tokenize_terms("Fix ERR-5042 in prod_db!"),
            ["fix", "err", "5042", "in", "prod", "db"],
        )
        self.assertEqual(practice.tokenize_terms("   ---!!!   "), [])
        self.assertEqual(practice.tokenize_terms("v2 API"), ["v2", "api"])


class Bm25Score(unittest.TestCase):
    def test_scores_matching_terms_and_length_normalization(self):
        idf = {"err": 1.5, "timeout": 2.0}
        short_doc = ["err", "timeout"]
        long_doc = ["err", "timeout", "extra", "words", "here", "today"]
        s_short = practice.bm25_score(["err", "timeout"], short_doc, 4.0, idf)
        s_long = practice.bm25_score(["err", "timeout"], long_doc, 4.0, idf)
        self.assertGreater(s_short, s_long)
        self.assertAlmostEqual(
            practice.bm25_score(["err"], ["err", "other"], 2.0, idf, k1=1.5, b=0.75),
            1.5,
            places=6,
        )

    def test_empty_doc_or_non_positive_avg_returns_zero(self):
        self.assertEqual(practice.bm25_score(["err"], [], 5.0, {"err": 1.0}), 0.0)
        self.assertEqual(practice.bm25_score(["err"], ["err"], 0.0, {"err": 1.0}), 0.0)
        self.assertEqual(practice.bm25_score(["missing"], ["err"], 2.0, {"err": 1.0}), 0.0)


class ReciprocalRankFusion(unittest.TestCase):
    def test_fuses_ranks_breaks_ties_and_deduplicates_per_list(self):
        lists = [["d1", "d2", "d1"], ["d2", "d3"]]
        fused = practice.reciprocal_rank_fusion(lists, k=60)
        self.assertEqual([item["id"] for item in fused], ["d2", "d1", "d3"])
        self.assertAlmostEqual(fused[0]["score"], 1.0 / 62 + 1.0 / 61, places=9)
        self.assertAlmostEqual(fused[1]["score"], 1.0 / 61, places=9)

    def test_top_n_and_invalid_k(self):
        fused = practice.reciprocal_rank_fusion([["b", "a"], ["a", "b"]], k=10, top_n=1)
        self.assertEqual(len(fused), 1)
        self.assertEqual(fused[0]["id"], "a")
        self.assertEqual(practice.reciprocal_rank_fusion([["a"]], k=10, top_n=0), [])
        with self.assertRaisesRegex(ValueError, "^invalid k$"):
            practice.reciprocal_rank_fusion([["a"]], k=-1)
