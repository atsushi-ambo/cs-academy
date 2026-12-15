import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class EstimateQps(unittest.TestCase):
    def test_standard_values(self):
        self.assertEqual(
            practice.estimate_qps(864_000, 10, 2.5),
            {"avg_qps": 100.0, "peak_qps": 250.0},
        )
        self.assertEqual(
            practice.estimate_qps(0, 5, 2.0),
            {"avg_qps": 0.0, "peak_qps": 0.0},
        )

    def test_invalid_inputs(self):
        for args in ((-1, 10, 2.0), (100, -1, 2.0), (100, 10, 0.5)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.estimate_qps(*args)


class EstimateStorageGb(unittest.TestCase):
    def test_multi_year_replicated(self):
        # 1,000,000 * 1,000 bytes = 1 GB/day * 365 * 5 * 3 = 5475.0 GB
        self.assertEqual(practice.estimate_storage_gb(1_000_000, 1000, 5, 3), 5475.0)
        self.assertEqual(practice.estimate_storage_gb(0, 500, 2, 1), 0.0)

    def test_invalid_inputs(self):
        for args in ((-1, 100, 5, 3), (10, -5, 5, 3), (10, 100, 0, 3), (10, 100, 5, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.estimate_storage_gb(*args)


class EstimateCacheGb(unittest.TestCase):
    def test_hot_working_set(self):
        # 50,000,000 * 1000 * 0.2 = 10,000,000,000 bytes = 10.0 GB
        self.assertEqual(practice.estimate_cache_gb(50_000_000, 1000, 0.2), 10.0)
        self.assertEqual(practice.estimate_cache_gb(1_000_000, 500, 1.0), 0.5)

    def test_invalid_inputs(self):
        for args in ((-1, 100, 0.2), (100, -1, 0.2), (100, 100, 0), (100, 100, 1.5)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.estimate_cache_gb(*args)
