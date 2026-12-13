import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class TopoSort(unittest.TestCase):
    def test_empty_and_isolated(self):
        self.assertEqual(practice.topo_sort([], []), [])
        self.assertEqual(practice.topo_sort(["b", "a"], []), ["a", "b"])

    def test_lexicographical_diamond(self):
        nodes = ["d", "c", "b", "a"]
        edges = [("a", "c"), ("a", "b"), ("b", "d"), ("c", "d")]
        orig_n, orig_e = list(nodes), list(edges)
        self.assertEqual(practice.topo_sort(nodes, edges), ["a", "b", "c", "d"])
        self.assertEqual(nodes, orig_n)
        self.assertEqual(edges, orig_e)

    def test_cycle_returns_none(self):
        self.assertIsNone(practice.topo_sort(["a", "b"], [("a", "b"), ("b", "a")]))
        self.assertIsNone(practice.topo_sort(["a"], [("a", "a")]))


class HasCycle(unittest.TestCase):
    def test_acyclic(self):
        self.assertFalse(practice.has_cycle(["a", "b", "c"], [("a", "b"), ("b", "c")]))
        self.assertFalse(practice.has_cycle([], []))

    def test_cyclic_and_self_loop(self):
        self.assertTrue(practice.has_cycle(["a", "b", "c"], [("a", "b"), ("b", "c"), ("c", "a")]))
        self.assertTrue(practice.has_cycle(["a", "b"], [("b", "b")]))


class LongestDagPath(unittest.TestCase):
    def test_empty_and_no_edges(self):
        self.assertEqual(practice.longest_dag_path([], []), 0)
        self.assertEqual(practice.longest_dag_path(["a", "b"], []), 0)

    def test_diamond_and_branches(self):
        nodes = ["a", "b", "c", "d", "e"]
        edges = [("a", "d"), ("a", "b"), ("b", "c"), ("c", "d"), ("d", "e")]
        self.assertEqual(practice.longest_dag_path(nodes, edges), 4)
