import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class TriageUseMetrics(unittest.TestCase):
    def test_flags_and_sorts_bottlenecks(self):
        resources = {
            "cpu": {"utilization": 0.91, "saturation": 3.0, "errors": 0},
            "disk": {"utilization": 0.50, "saturation": 0.0, "errors": 2},
            "ram": {"utilization": 0.40, "saturation": 0.0, "errors": 0},
            "nic": {"utilization": 0.88, "saturation": 1.0, "errors": 1},
        }
        self.assertEqual(
            practice.triage_use_metrics(resources),
            [
                ("nic", ("errors", "saturated", "high_utilization")),
                ("cpu", ("saturated", "high_utilization")),
                ("disk", ("errors",)),
            ],
        )


class SummarizeRedWindow(unittest.TestCase):
    def test_computes_rate_errors_and_percentiles(self):
        requests = [(True, 10) for _ in range(95)] + [(True, 50) for _ in range(4)] + [(False, 500)]
        summary = practice.summarize_red_window(requests)
        self.assertEqual(
            summary,
            {
                "count": 100,
                "error_rate": 0.01,
                "mean_ms": 16.5,
                "p95_ms": 10,
                "p99_ms": 50,
            },
        )

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            practice.summarize_red_window([])


class SimulateMmQueueBacklog(unittest.TestCase):
    def test_tracks_burst_accumulation_and_drain(self):
        history, max_backlog = practice.simulate_mm_queue_backlog([8, 15, 12, 5, 5], 10)
        self.assertEqual(
            history,
            [(0, 8), (5, 10), (7, 10), (2, 10), (0, 7)],
        )
        self.assertEqual(max_backlog, 7)

    def test_validates_inputs(self):
        with self.assertRaises(ValueError):
            practice.simulate_mm_queue_backlog([1], 0)
        with self.assertRaises(ValueError):
            practice.simulate_mm_queue_backlog([-1], 5)
