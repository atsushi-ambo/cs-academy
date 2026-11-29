import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class Locate(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(practice.locate(0, 8, 3), (0, 0))
        self.assertEqual(practice.locate(7, 8, 3), (0, 0))
        self.assertEqual(practice.locate(8, 8, 3), (1, 1))

    def test_slots_wrap(self):
        self.assertEqual(practice.locate(19, 4, 3), (4, 1))
        self.assertEqual(practice.locate(90, 6, 1), (15, 0))
        self.assertEqual(practice.locate(40001, 5, 7), (8000, 6))


class Trace(unittest.TestCase):
    def test_nearby_and_repeated_reads(self):
        addresses = [0, 3, 4, 7, 0, 4]
        self.assertEqual(practice.trace(addresses, 4, 2), "MHMHHH")
        self.assertEqual(addresses, [0, 3, 4, 7, 0, 4])

    def test_conflict_replaces_only_its_slot(self):
        self.assertEqual(practice.trace([1, 2, 3, 2, 1, 3], 1, 2), "MMMHMM")
        self.assertEqual(practice.trace([0, 3, 8, 0], 4, 2), "MHMM")

    def test_cold_and_empty(self):
        self.assertEqual(practice.trace([], 5, 1), "")
        self.assertEqual(practice.trace([14], 3, 4), "M")
        self.assertEqual(practice.trace([14], 3, 4), "M")


class CompareTraces(unittest.TestCase):
    def test_compare_cold_runs(self):
        traces = [[0, 1, 0], [0, 4, 0], [], [0, 1, 0]]
        self.assertEqual(practice.compare_traces(traces, 2, 2), [1, 3, 0, 1])
        self.assertEqual(traces, [[0, 1, 0], [0, 4, 0], [], [0, 1, 0]])
        self.assertEqual(practice.compare_traces([[0], [0]], 1, 1), [1, 1])

    def test_empty_and_reuse(self):
        self.assertEqual(practice.compare_traces([], 6, 3), [])
        self.assertEqual(practice.compare_traces([[5, 6, 11, 5]], 6, 3), [2])
