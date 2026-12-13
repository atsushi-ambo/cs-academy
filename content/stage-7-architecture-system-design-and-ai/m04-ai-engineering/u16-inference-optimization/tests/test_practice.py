import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class KvCacheBytes(unittest.TestCase):
    def test_computes_exact_kv_cache_bytes(self):
        # 2 * 1 * 1 * 32 * 8 * 128 * 2 = 131072 bytes per token
        self.assertEqual(practice.kv_cache_bytes(1, 1, 32, 8, 128, bytes_per_elem=2), 131_072)
        self.assertEqual(practice.kv_cache_bytes(4, 2048, 32, 8, 128, bytes_per_elem=2), 1_073_741_824)

    def test_rejects_non_positive_dimensions(self):
        for bad in ((0, 10, 32, 8, 128), (1, 0, 32, 8, 128), (1, 10, 32, 0, 128), (1, 10, 32, 8, 128, 0)):
            with self.assertRaisesRegex(ValueError, "^invalid kv cache configuration$"):
                practice.kv_cache_bytes(*bad)


class MaxConcurrentSequences(unittest.TestCase):
    def test_computes_sequence_capacity_and_zero_when_oom(self):
        cap = practice.max_concurrent_sequences(
            vram_gb=24.0,
            params_billions=8.0,
            weight_bits=4,
            seq_len=4096,
            num_layers=32,
            num_kv_heads=8,
            head_dim=128,
            kv_bytes_per_elem=2,
            reserve_gb=2.0,
        )
        # weights = 4 GB, reserve = 2 GB -> 18e9 bytes free; per_seq = 536_870_912 bytes -> 33
        self.assertEqual(cap, 33)
        oom = practice.max_concurrent_sequences(16.0, 14.0, 16, 4096, 32, 8, 128)
        self.assertEqual(oom, 0)

    def test_rejects_invalid_serving_budget(self):
        with self.assertRaisesRegex(ValueError, "^invalid serving budget$"):
            practice.max_concurrent_sequences(24.0, 8.0, 3, 4096, 32, 8, 128)
        with self.assertRaisesRegex(ValueError, "^invalid serving budget$"):
            practice.max_concurrent_sequences(0.0, 8.0, 4, 4096, 32, 8, 128)


class SimulateContinuousBatching(unittest.TestCase):
    def test_schedules_iteration_level_slots_and_completion_steps(self):
        result = practice.simulate_continuous_batching([2, 6, 4], max_batch_size=2)
        self.assertEqual(result["total_steps"], 6)
        self.assertEqual(result["completion_steps"], [2, 6, 6])
        self.assertAlmostEqual(result["utilization"], 1.0, places=6)

        early = practice.simulate_continuous_batching([2, 6, 2], max_batch_size=2)
        self.assertEqual(early["total_steps"], 6)
        self.assertEqual(early["completion_steps"], [2, 6, 4])
        self.assertAlmostEqual(early["utilization"], 10.0 / 12.0, places=6)

        empty = practice.simulate_continuous_batching([], max_batch_size=4)
        self.assertEqual(empty, {"total_steps": 0, "utilization": 0.0, "completion_steps": []})

    def test_rejects_invalid_batching_inputs(self):
        with self.assertRaisesRegex(ValueError, "^invalid batching inputs$"):
            practice.simulate_continuous_batching([2, 3], max_batch_size=0)
        with self.assertRaisesRegex(ValueError, "^invalid batching inputs$"):
            practice.simulate_continuous_batching([2, 0], max_batch_size=2)
