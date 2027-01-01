import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from exercises import practice as m


class SummarizeMetric(unittest.TestCase):
    def test_cleans_and_summarizes_with_outlier(self):
        raw = [10, 12, None, True, float("nan"), float("inf"), 12, 14, 502]
        result = m.summarize_metric(raw, trim_fraction=0.2)
        self.assertEqual(
            result,
            {
                "count": 5,
                "dropped": 4,
                "mean": 110.0,
                "median": 12.0,
                "trimmed_mean": 12.6667,
                "std": 219.1392,
            },
        )

    def test_single_value_std_is_zero(self):
        result = m.summarize_metric([42])
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["std"], 0.0)
        self.assertEqual(result["trimmed_mean"], 42.0)

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            m.summarize_metric([None, float("nan")])
        with self.assertRaises(ValueError):
            m.summarize_metric([1, 2, 3], trim_fraction=0.5)


class PearsonCorrelation(unittest.TestCase):
    def test_positive_and_negative(self):
        self.assertEqual(m.pearson_correlation([1, 2, 3, 4], [2, 4, 6, 8]), 1.0)
        self.assertEqual(m.pearson_correlation([1, 2, 3, 4], [8, 6, 4, 2]), -1.0)

    def test_drops_invalid_pairs(self):
        xs = [1, None, 2, 3, True]
        ys = [2, 99, 4, 6, 100]
        self.assertEqual(m.pearson_correlation(xs, ys), 1.0)

    def test_error_cases(self):
        with self.assertRaises(ValueError):
            m.pearson_correlation([1, 2], [1])
        with self.assertRaises(ValueError):
            m.pearson_correlation([1, None], [2, 3])
        with self.assertRaises(ValueError):
            m.pearson_correlation([5, 5, 5], [1, 2, 3])


class AbTestSummary(unittest.TestCase):
    def test_significant_without_srm(self):
        res = m.ab_test_summary(100, 1000, 130, 1000)
        self.assertEqual(res["control_rate"], 0.1)
        self.assertEqual(res["treat_rate"], 0.13)
        self.assertEqual(res["lift"], 0.03)
        self.assertEqual(res["z_score"], 2.1027)
        self.assertEqual(res["p_value"], 0.0355)
        self.assertEqual(res["srm_chi2"], 0.0)
        self.assertFalse(res["srm_alert"])
        self.assertTrue(res["significant"])

    def test_srm_alert_blocks_significance(self):
        res = m.ab_test_summary(520, 5200, 624, 4800, expected_treat_share=0.5)
        self.assertTrue(res["srm_alert"])
        self.assertFalse(res["significant"])

    def test_zero_variance_rates(self):
        res = m.ab_test_summary(0, 100, 0, 100)
        self.assertEqual(res["z_score"], 0.0)
        self.assertEqual(res["p_value"], 1.0)
        self.assertFalse(res["significant"])

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            m.ab_test_summary(10, 0, 10, 10)
        with self.assertRaises(ValueError):
            m.ab_test_summary(11, 10, 5, 10)
        with self.assertRaises(ValueError):
            m.ab_test_summary(5, 10, 5, 10, expected_treat_share=1.0)


if __name__ == "__main__":
    unittest.main()
