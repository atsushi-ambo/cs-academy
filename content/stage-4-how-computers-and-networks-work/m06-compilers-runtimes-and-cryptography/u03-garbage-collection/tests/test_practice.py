import sys
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RefcountReclaim(unittest.TestCase):
    def test_cascade_and_cycle(self):
        heap = {"a": ["b"], "b": [], "c": ["d"], "d": ["c"], "root": ["x"], "x": []}
        orig = deepcopy(heap)
        self.assertEqual(practice.refcount_reclaim(heap, ["root"]), {"a", "b"})
        self.assertEqual(heap, orig)

    def test_empty_and_missing_ids(self):
        self.assertEqual(practice.refcount_reclaim({}, ["r"]), set())
        self.assertEqual(practice.refcount_reclaim({"a": ["ghost"]}, []), {"a"})


class MarkAndSweep(unittest.TestCase):
    def test_reclaims_cycles(self):
        heap = {"root": ["a"], "a": ["root"], "c1": ["c2"], "c2": ["c1", "p"], "p": []}
        orig = deepcopy(heap)
        live, garbage = practice.mark_and_sweep(heap, ["root", "missing"])
        self.assertEqual(live, {"root", "a"})
        self.assertEqual(garbage, {"c1", "c2", "p"})
        self.assertEqual(heap, orig)


class FindLeakedCycles(unittest.TestCase):
    def test_leaked_cycle_and_tail(self):
        heap = {
            "root": ["ok"],
            "ok": [],
            "dead_acyclic": [],
            "c1": ["c2"],
            "c2": ["c1", "tail"],
            "tail": [],
        }
        self.assertEqual(practice.find_leaked_cycles(heap, ["root"]), {"c1", "c2", "tail"})

    def test_no_leaks(self):
        heap = {"a": ["b"], "b": []}
        self.assertEqual(practice.find_leaked_cycles(heap, []), set())
