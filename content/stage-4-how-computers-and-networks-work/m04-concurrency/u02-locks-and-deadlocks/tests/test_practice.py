import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class HasDeadlock(unittest.TestCase):
    def test_detects_cycles(self):
        self.assertTrue(practice.has_deadlock({"A": "T1", "B": "T2"}, {"T1": "B", "T2": "A"}))
        self.assertTrue(
            practice.has_deadlock(
                {"A": "T1", "B": "T2", "C": "T3"},
                {"T1": "B", "T2": "C", "T3": "A"},
            )
        )

    def test_no_cycle(self):
        self.assertFalse(practice.has_deadlock({"A": "T1", "B": "T2"}, {"T1": "B"}))
        self.assertFalse(practice.has_deadlock({"A": "T1"}, {"T2": "C"}))
        self.assertFalse(practice.has_deadlock({}, {}))


class ApplyTransfers(unittest.TestCase):
    def test_transfers_and_lock_order(self):
        initial = {1: 100, 2: 50}
        acc, statuses, log = practice.apply_transfers(
            initial,
            [(2, 1, 30), (1, 2, 200), (1, 1, 10), (1, 2, 25)],
        )
        self.assertEqual(initial, {1: 100, 2: 50})
        self.assertEqual(acc, {1: 105, 2: 45})
        self.assertEqual(statuses, ["ok", "rejected", "rejected", "ok"])
        self.assertEqual(log, [(1, 2), (1, 2), (1, 1), (1, 2)])
