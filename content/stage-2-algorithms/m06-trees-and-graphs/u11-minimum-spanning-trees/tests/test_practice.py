import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class KruskalMstWeight(unittest.TestCase):
    def test_trivial_and_disconnected(self):
        self.assertEqual(practice.kruskal_mst_weight(0, []), 0)
        self.assertEqual(practice.kruskal_mst_weight(1, []), 0)
        self.assertIsNone(practice.kruskal_mst_weight(3, [(0, 1, 2)]))

    def test_connected_and_negative_weights(self):
        edges = [(0, 1, 1), (0, 2, 4), (1, 2, 2), (1, 3, 5), (2, 3, 3)]
        orig = list(edges)
        self.assertEqual(practice.kruskal_mst_weight(4, edges), 6)
        self.assertEqual(edges, orig)
        self.assertEqual(practice.kruskal_mst_weight(3, [(0, 1, -3), (1, 2, 2), (0, 2, -1)]), -4)


class PrimMstWeight(unittest.TestCase):
    def test_trivial_and_disconnected(self):
        self.assertEqual(practice.prim_mst_weight(0, []), 0)
        self.assertEqual(practice.prim_mst_weight(1, []), 0)
        self.assertIsNone(practice.prim_mst_weight(4, [(0, 1, 2), (2, 3, 1)]))

    def test_connected_and_parallel_edges(self):
        edges = [(0, 1, 5), (0, 1, 1), (1, 2, 2), (0, 2, 4), (2, 3, 3)]
        orig = list(edges)
        self.assertEqual(practice.prim_mst_weight(4, edges), 6)
        self.assertEqual(edges, orig)


class MstEdges(unittest.TestCase):
    def test_deterministic_selection(self):
        edges = [(0, 1, 2), (1, 2, 2), (0, 2, 2), (2, 3, 1)]
        orig = list(edges)
        self.assertEqual(practice.mst_edges(4, edges), [(2, 3, 1), (0, 1, 2), (0, 2, 2)])
        self.assertEqual(edges, orig)

    def test_disconnected_and_single(self):
        self.assertEqual(practice.mst_edges(1, []), [])
        self.assertIsNone(practice.mst_edges(3, [(0, 1, 1)]))
