import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class DownsampleAvg(unittest.TestCase):
    def test_buckets_and_averages(self):
        pts = [(65, 80), (10, 40), (20, 60), (75, 100)]
        self.assertEqual(practice.downsample_avg(pts, 60), [(0, 50.0), (60, 90.0)])
        self.assertEqual(practice.downsample_avg([], 60), [])

    def test_invalid_bucket(self):
        for bad in (0, -10, True):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                practice.downsample_avg([(0, 1)], bad)


class EvaluateThresholdAlert(unittest.TestCase):
    def test_consecutive_and_unsorted(self):
        pts = [(30, 95), (10, 92), (20, 94)]
        self.assertTrue(practice.evaluate_threshold_alert(pts, 90, 3))
        flapping = [(10, 95), (20, 50), (30, 96)]
        self.assertFalse(practice.evaluate_threshold_alert(flapping, 90, 2))

    def test_invalid_min_consecutive(self):
        for bad in (0, -1, True):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                practice.evaluate_threshold_alert([(1, 100)], 50, bad)


class GroupAlerts(unittest.TestCase):
    def test_groups_by_label_tuple(self):
        alerts = [
            {"name": "HighCPU", "labels": {"service": "api", "env": "prod"}},
            {"name": "HighMem", "labels": {"service": "api", "env": "prod"}},
            {"name": "DiskFull", "labels": {"service": "db"}},
        ]
        self.assertEqual(
            practice.group_alerts(alerts, ["service", "env"]),
            {
                ("api", "prod"): ["HighCPU", "HighMem"],
                ("db", ""): ["DiskFull"],
            },
        )
