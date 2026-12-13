import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class CountComponents(unittest.TestCase):
    def test_empty_and_isolated(self):
        self.assertEqual(practice.count_components(0, []), 0)
        self.assertEqual(practice.count_components(4, []), 4)

    def test_merges_and_cycles(self):
        edges = [(0, 1), (1, 2), (0, 2), (3, 4)]
        orig = list(edges)
        self.assertEqual(practice.count_components(6, edges), 3)
        self.assertEqual(edges, orig)

    def test_large_chain(self):
        edges = [(i, i + 1) for i in range(999)]
        self.assertEqual(practice.count_components(1000, edges), 1)


class FindRedundantEdge(unittest.TestCase):
    def test_acyclic(self):
        self.assertIsNone(practice.find_redundant_edge(4, [(0, 1), (1, 2), (2, 3)]))

    def test_cycle_and_self_loop(self):
        edges = [(0, 1), (1, 2), (2, 0), (2, 3)]
        orig = list(edges)
        self.assertEqual(practice.find_redundant_edge(4, edges), (2, 0))
        self.assertEqual(edges, orig)
        self.assertEqual(practice.find_redundant_edge(3, [(1, 1)]), (1, 1))


class LargestComponentSize(unittest.TestCase):
    def test_zero_and_singletons(self):
        self.assertEqual(practice.largest_component_size(0, []), 0)
        self.assertEqual(practice.largest_component_size(3, []), 1)

    def test_multiple_groups_and_duplicate_edges(self):
        edges = [(0, 1), (1, 2), (0, 2), (3, 4)]
        orig = list(edges)
        self.assertEqual(practice.largest_component_size(6, edges), 3)
        self.assertEqual(edges, orig)
