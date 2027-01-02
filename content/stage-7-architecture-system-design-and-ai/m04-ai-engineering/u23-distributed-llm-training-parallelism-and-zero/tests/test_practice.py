import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ZeroMemoryPerGpuGb(unittest.TestCase):
    def test_stage_zero_replicated(self):
        self.assertEqual(practice.zero_memory_per_gpu_gb(7, 1, 0), 112.0)
        self.assertEqual(practice.zero_memory_per_gpu_gb(7, 8, 0), 112.0)

    def test_stages_one_to_three(self):
        self.assertEqual(practice.zero_memory_per_gpu_gb(7, 4, 1), 49.0)
        self.assertEqual(practice.zero_memory_per_gpu_gb(7, 4, 2), 38.5)
        self.assertEqual(practice.zero_memory_per_gpu_gb(7, 4, 3), 28.0)

    def test_rounding_and_fractional_params(self):
        self.assertEqual(practice.zero_memory_per_gpu_gb(1.5, 3, 1), 12.0)
        self.assertEqual(practice.zero_memory_per_gpu_gb(7, 3, 2), 46.67)
        self.assertEqual(practice.zero_memory_per_gpu_gb(70, 64, 3), 17.5)

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            practice.zero_memory_per_gpu_gb(0, 4, 1)
        with self.assertRaises(ValueError):
            practice.zero_memory_per_gpu_gb(-7, 4, 1)
        with self.assertRaises(ValueError):
            practice.zero_memory_per_gpu_gb(float("inf"), 4, 1)
        with self.assertRaises(ValueError):
            practice.zero_memory_per_gpu_gb(float("nan"), 4, 1)
        with self.assertRaises(ValueError):
            practice.zero_memory_per_gpu_gb(True, 4, 1)
        with self.assertRaises(ValueError):
            practice.zero_memory_per_gpu_gb(7, 0, 1)
        with self.assertRaises(ValueError):
            practice.zero_memory_per_gpu_gb(7, 2.5, 1)
        with self.assertRaises(ValueError):
            practice.zero_memory_per_gpu_gb(7, True, 1)
        with self.assertRaises(ValueError):
            practice.zero_memory_per_gpu_gb(7, 4, 4)
        with self.assertRaises(ValueError):
            practice.zero_memory_per_gpu_gb(7, 4, -1)
        with self.assertRaises(ValueError):
            practice.zero_memory_per_gpu_gb(7, 4, False)


class PipelineBubbleFraction(unittest.TestCase):
    def test_single_stage_no_bubble(self):
        self.assertEqual(practice.pipeline_bubble_fraction(1, 1), 0.0)
        self.assertEqual(practice.pipeline_bubble_fraction(1, 16), 0.0)

    def test_common_schedules(self):
        self.assertEqual(practice.pipeline_bubble_fraction(4, 12), 0.2)
        self.assertEqual(practice.pipeline_bubble_fraction(4, 4), 0.4286)
        self.assertEqual(practice.pipeline_bubble_fraction(8, 32), 0.1795)
        self.assertEqual(practice.pipeline_bubble_fraction(4, 1), 0.75)

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            practice.pipeline_bubble_fraction(0, 4)
        with self.assertRaises(ValueError):
            practice.pipeline_bubble_fraction(4, 0)
        with self.assertRaises(ValueError):
            practice.pipeline_bubble_fraction(-2, 4)
        with self.assertRaises(ValueError):
            practice.pipeline_bubble_fraction(2.0, 4)
        with self.assertRaises(ValueError):
            practice.pipeline_bubble_fraction(True, 4)
        with self.assertRaises(ValueError):
            practice.pipeline_bubble_fraction(4, False)


class ChooseParallelismPlan(unittest.TestCase):
    def test_valid_meshes(self):
        self.assertEqual(
            practice.choose_parallelism_plan(64, 4, 2),
            {"tp": 4, "pp": 2, "dp": 8, "model_replica_gpus": 8},
        )
        self.assertEqual(
            practice.choose_parallelism_plan(8, 1, 1),
            {"tp": 1, "pp": 1, "dp": 8, "model_replica_gpus": 1},
        )
        self.assertEqual(
            practice.choose_parallelism_plan(32, 8, 4),
            {"tp": 8, "pp": 4, "dp": 1, "model_replica_gpus": 32},
        )

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            practice.choose_parallelism_plan(10, 4, 2)
        with self.assertRaises(ValueError):
            practice.choose_parallelism_plan(0, 1, 1)
        with self.assertRaises(ValueError):
            practice.choose_parallelism_plan(8, 0, 2)
        with self.assertRaises(ValueError):
            practice.choose_parallelism_plan(8, 2, -1)
        with self.assertRaises(ValueError):
            practice.choose_parallelism_plan(8.0, 2, 2)
        with self.assertRaises(ValueError):
            practice.choose_parallelism_plan(8, True, 2)


if __name__ == "__main__":
    unittest.main()
