import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class AcquireLock(unittest.TestCase):
    def test_shared_locks_coexist_and_block_exclusive(self):
        table = {}
        ok1, table = practice.acquire_lock(table, "T1", "k", "S")
        ok2, table = practice.acquire_lock(table, "T2", "k", "S")
        ok3, table2 = practice.acquire_lock(table, "T3", "k", "X")
        self.assertTrue(ok1)
        self.assertTrue(ok2)
        self.assertFalse(ok3)
        self.assertEqual(table2["k"], {"T1": "S", "T2": "S"})

    def test_sole_holder_upgrades_and_blocks_others(self):
        orig = {"k": {"T1": "S"}}
        ok, upgraded = practice.acquire_lock(orig, "T1", "k", "X")
        self.assertTrue(ok)
        self.assertEqual(upgraded["k"], {"T1": "X"})
        self.assertEqual(orig["k"], {"T1": "S"})
        ok_read, _ = practice.acquire_lock(upgraded, "T2", "k", "S")
        self.assertFalse(ok_read)


class HasDeadlock(unittest.TestCase):
    def test_detects_cycle(self):
        self.assertTrue(practice.has_deadlock({"T1": ["T2"], "T2": ["T3"], "T3": ["T1"]}))
        self.assertTrue(practice.has_deadlock({"T1": ["T1"]}))

    def test_dag_without_cycle_returns_false(self):
        self.assertFalse(practice.has_deadlock({"T1": ["T2", "T3"], "T2": ["T3"], "T3": []}))
        self.assertFalse(practice.has_deadlock({}))


class SsiShouldAbort(unittest.TestCase):
    def test_two_consecutive_edges_and_two_cycle_trigger_abort(self):
        self.assertTrue(practice.ssi_should_abort([("T1", "T2"), ("T2", "T3")]))
        self.assertTrue(practice.ssi_should_abort([("T1", "T2"), ("T2", "T1")]))

    def test_isolated_or_self_edges_do_not_abort(self):
        self.assertFalse(practice.ssi_should_abort([("T1", "T2"), ("T3", "T4")]))
        self.assertFalse(practice.ssi_should_abort([("T1", "T1"), ("T1", "T2")]))
        self.assertFalse(practice.ssi_should_abort([]))
