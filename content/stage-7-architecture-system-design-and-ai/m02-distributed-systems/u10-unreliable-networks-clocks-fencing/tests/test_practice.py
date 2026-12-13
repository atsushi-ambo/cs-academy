import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class IsLeaseValid(unittest.TestCase):
    def test_valid_and_boundary_leases(self):
        self.assertTrue(practice.is_lease_valid(90.0, 100.0, 5.0))
        self.assertFalse(practice.is_lease_valid(95.0, 100.0, 5.0))
        self.assertFalse(practice.is_lease_valid(98.0, 100.0, 5.0))
        self.assertFalse(practice.is_lease_valid(105.0, 100.0, 1.0))


class ApplyFencedWrite(unittest.TestCase):
    def test_accepts_higher_token_and_rejects_stale_or_equal(self):
        state = {"data": {"k": "v0"}, "max_token": 10}
        ok1, state1 = practice.apply_fenced_write(state, "k", "v1", 12)
        self.assertTrue(ok1)
        self.assertEqual(state1, {"data": {"k": "v1"}, "max_token": 12})
        self.assertEqual(state, {"data": {"k": "v0"}, "max_token": 10})

        ok2, state2 = practice.apply_fenced_write(state1, "k", "stale", 11)
        self.assertFalse(ok2)
        self.assertEqual(state2, {"data": {"k": "v1"}, "max_token": 12})

        ok3, state3 = practice.apply_fenced_write(state1, "k", "dup", 12)
        self.assertFalse(ok3)
        self.assertEqual(state3, {"data": {"k": "v1"}, "max_token": 12})


class HlcReceive(unittest.TestCase):
    def test_all_four_branches(self):
        self.assertEqual(practice.hlc_receive(120, 110, 5, 115, 3), (120, 0))
        self.assertEqual(practice.hlc_receive(100, 110, 5, 105, 3), (110, 6))
        self.assertEqual(practice.hlc_receive(100, 105, 5, 110, 3), (110, 4))
        self.assertEqual(practice.hlc_receive(100, 110, 2, 110, 7), (110, 8))
