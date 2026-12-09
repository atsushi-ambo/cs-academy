import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class EstimateQps(unittest.TestCase):
    def test_exact_and_rounded_values(self):
        self.assertEqual(
            practice.estimate_qps(86_400, 5, 3.0),
            {"avg_qps": 5.0, "peak_qps": 15.0},
        )
        self.assertEqual(
            practice.estimate_qps(1_000_000, 10),
            {"avg_qps": 115.74, "peak_qps": 231.48},
        )

    def test_zero_traffic(self):
        self.assertEqual(
            practice.estimate_qps(0, 10, 2.0),
            {"avg_qps": 0.0, "peak_qps": 0.0},
        )

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            practice.estimate_qps(-1, 5, 2.0)
        with self.assertRaises(ValueError):
            practice.estimate_qps(100, -2, 2.0)
        with self.assertRaises(ValueError):
            practice.estimate_qps(100, 5, 0.5)


class EstimateStorageGb(unittest.TestCase):
    def test_multi_year_storage(self):
        self.assertEqual(practice.estimate_storage_gb(1_000_000, 500, 2), 365.0)
        self.assertEqual(practice.estimate_storage_gb(100_000, 256, 5), 46.72)

    def test_zero_values(self):
        self.assertEqual(practice.estimate_storage_gb(0, 500, 5), 0.0)
        self.assertEqual(practice.estimate_storage_gb(1000, 500, 0), 0.0)

    def test_negative_inputs_raise(self):
        with self.assertRaises(ValueError):
            practice.estimate_storage_gb(-10, 100, 1)
        with self.assertRaises(ValueError):
            practice.estimate_storage_gb(10, -100, 1)
        with self.assertRaises(ValueError):
            practice.estimate_storage_gb(10, 100, -1)


class FindBottlenecks(unittest.TestCase):
    def test_identifies_strictly_over_limit_sorted(self):
        metrics = {"qps": 4000, "ram_gb": 16, "bandwidth_mbps": 1200}
        limits = {"qps": 3000, "ram_gb": 16, "bandwidth_mbps": 1000}
        self.assertEqual(
            practice.find_bottlenecks(metrics, limits),
            ["bandwidth_mbps", "qps"],
        )
        self.assertEqual(metrics, {"qps": 4000, "ram_gb": 16, "bandwidth_mbps": 1200})
        self.assertEqual(limits, {"qps": 3000, "ram_gb": 16, "bandwidth_mbps": 1000})

    def test_ignores_unmatched_keys(self):
        metrics = {"qps": 5000, "extra": 9999}
        limits = {"qps": 6000, "missing": 1}
        self.assertEqual(practice.find_bottlenecks(metrics, limits), [])
