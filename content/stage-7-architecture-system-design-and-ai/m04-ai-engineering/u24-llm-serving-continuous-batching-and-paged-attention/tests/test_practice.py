import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class KvCacheBlocksNeeded(unittest.TestCase):
    def test_zero_length(self):
        self.assertEqual(
            practice.kv_cache_blocks_needed(0, 16),
            {"blocks": 0, "wasted_slots": 0},
        )

    def test_exact_and_partial_blocks(self):
        self.assertEqual(
            practice.kv_cache_blocks_needed(32, 16),
            {"blocks": 2, "wasted_slots": 0},
        )
        self.assertEqual(
            practice.kv_cache_blocks_needed(33, 16),
            {"blocks": 3, "wasted_slots": 15},
        )
        self.assertEqual(
            practice.kv_cache_blocks_needed(17, 16),
            {"blocks": 2, "wasted_slots": 15},
        )
        self.assertEqual(
            practice.kv_cache_blocks_needed(1, 1),
            {"blocks": 1, "wasted_slots": 0},
        )

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            practice.kv_cache_blocks_needed(-1, 16)
        with self.assertRaises(ValueError):
            practice.kv_cache_blocks_needed(16, 0)
        with self.assertRaises(ValueError):
            practice.kv_cache_blocks_needed(16, -4)
        with self.assertRaises(ValueError):
            practice.kv_cache_blocks_needed(True, 16)
        with self.assertRaises(ValueError):
            practice.kv_cache_blocks_needed(16, False)
        with self.assertRaises(ValueError):
            practice.kv_cache_blocks_needed(16.0, 16)


class SimulateContinuousBatching(unittest.TestCase):
    def test_empty_requests(self):
        self.assertEqual(
            practice.simulate_continuous_batching([], 4),
            {"total_ticks": 0, "completion_tick": {}},
        )

    def test_backfill_on_next_tick(self):
        requests = [
            {"id": "a", "decode_steps": 2},
            {"id": "b", "decode_steps": 4},
            {"id": "c", "decode_steps": 1},
        ]
        self.assertEqual(
            practice.simulate_continuous_batching(requests, 2),
            {"total_ticks": 4, "completion_tick": {"a": 2, "c": 3, "b": 4}},
        )

    def test_single_slot_and_wide_batch(self):
        requests = [
            {"id": "r1", "decode_steps": 2},
            {"id": "r2", "decode_steps": 3},
        ]
        self.assertEqual(
            practice.simulate_continuous_batching(requests, 1),
            {"total_ticks": 5, "completion_tick": {"r1": 2, "r2": 5}},
        )
        self.assertEqual(
            practice.simulate_continuous_batching(requests, 8),
            {"total_ticks": 3, "completion_tick": {"r1": 2, "r2": 3}},
        )

    def test_input_not_mutated(self):
        requests = [{"id": "x", "decode_steps": 2}]
        practice.simulate_continuous_batching(requests, 1)
        self.assertEqual(requests, [{"id": "x", "decode_steps": 2}])

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            practice.simulate_continuous_batching([], 0)
        with self.assertRaises(ValueError):
            practice.simulate_continuous_batching([], -2)
        with self.assertRaises(ValueError):
            practice.simulate_continuous_batching([], True)
        with self.assertRaises(ValueError):
            practice.simulate_continuous_batching([{"id": "a", "decode_steps": 0}], 2)
        with self.assertRaises(ValueError):
            practice.simulate_continuous_batching([{"id": "a", "decode_steps": -3}], 2)
        with self.assertRaises(ValueError):
            practice.simulate_continuous_batching([{"id": "a", "decode_steps": True}], 2)


class EstimateServingSlo(unittest.TestCase):
    def test_meets_slo_boundary(self):
        ttft = [float(i) for i in range(1, 21)]
        tpot = [10, 12, 11, 14, 15, 13, 16, 17, 18, 20, 19, 22, 21, 24, 23, 25, 26, 27, 28, 30]
        self.assertEqual(
            practice.estimate_serving_slo(ttft, tpot, 19.0, 28.0),
            {"p95_ttft_ms": 19.0, "p95_tpot_ms": 28.0, "meets_slo": True},
        )

    def test_fails_one_metric(self):
        ttft = [100, 120, 140, 160, 180, 200, 220, 240, 260, 500]
        tpot = [10, 12, 15, 18, 20]
        self.assertEqual(
            practice.estimate_serving_slo(ttft, tpot, 400, 25),
            {"p95_ttft_ms": 500.0, "p95_tpot_ms": 20.0, "meets_slo": False},
        )

    def test_single_element_lists(self):
        self.assertEqual(
            practice.estimate_serving_slo([150], [25], 200, 20),
            {"p95_ttft_ms": 150.0, "p95_tpot_ms": 25.0, "meets_slo": False},
        )

    def test_empty_lists_raise(self):
        with self.assertRaises(ValueError):
            practice.estimate_serving_slo([], [10], 200, 20)
        with self.assertRaises(ValueError):
            practice.estimate_serving_slo([100], [], 200, 20)


if __name__ == "__main__":
    unittest.main()
