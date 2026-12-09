import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RangeShard(unittest.TestCase):
    def test_boundaries_and_exact_matches(self):
        bounds = ["g", "n", "t"]
        self.assertEqual(practice.range_shard("a", bounds), 0)
        self.assertEqual(practice.range_shard("g", bounds), 1)
        self.assertEqual(practice.range_shard("m", bounds), 1)
        self.assertEqual(practice.range_shard("n", bounds), 2)
        self.assertEqual(practice.range_shard("z", bounds), 3)

    def test_empty_boundaries_always_shard_zero(self):
        self.assertEqual(practice.range_shard(42, []), 0)


class RingLookup(unittest.TestCase):
    def test_clockwise_lookup_and_exact_hit(self):
        ring = [(10, "a"), (50, "b"), (90, "c")]
        self.assertEqual(practice.ring_lookup(ring, 5), "a")
        self.assertEqual(practice.ring_lookup(ring, 10), "a")
        self.assertEqual(practice.ring_lookup(ring, 45), "b")
        self.assertEqual(practice.ring_lookup(ring, 50), "b")
        self.assertEqual(practice.ring_lookup(ring, 89), "c")

    def test_wrap_around_to_first_node(self):
        ring = [(10, "a"), (50, "b"), (90, "c")]
        self.assertEqual(practice.ring_lookup(ring, 91), "a")
        self.assertEqual(practice.ring_lookup(ring, 999), "a")

    def test_empty_ring_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, "^empty ring$"):
            practice.ring_lookup([], 10)


class RebalanceMoves(unittest.TestCase):
    def test_counts_changed_assignments(self):
        old_map = {"k1": "s0", "k2": "s1", "k3": "s2", "k4": "s0"}
        new_map = {"k1": "s0", "k2": "s3", "k3": "s2", "k4": "s3"}
        self.assertEqual(practice.rebalance_moves(old_map, new_map), 2)

    def test_no_moves_and_empty(self):
        self.assertEqual(practice.rebalance_moves({"a": 1}, {"a": 1}), 0)
        self.assertEqual(practice.rebalance_moves({}, {}), 0)
