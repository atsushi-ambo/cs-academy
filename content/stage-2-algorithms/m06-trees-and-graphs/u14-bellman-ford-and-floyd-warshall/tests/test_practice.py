import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class BellmanFord(unittest.TestCase):
    def test_negative_edges_without_cycle(self):
        edges = [(0, 1, 4), (0, 2, 5), (2, 1, -3), (1, 3, 2)]
        self.assertEqual(practice.bellman_ford(4, edges, 0), [0, 2, 5, 4])

    def test_reverse_order_and_unreachable(self):
        edges = [(2, 3, 2), (1, 2, 2), (0, 1, 2)]
        self.assertEqual(practice.bellman_ford(5, edges, 0), [0, 2, 4, 6, float("inf")])

    def test_disconnected_negative_cycle_is_ignored(self):
        edges = [(0, 1, 3), (2, 3, -2), (3, 2, 1)]
        self.assertEqual(practice.bellman_ford(4, edges, 0), [0, 3, float("inf"), float("inf")])

    def test_reachable_negative_cycle_raises(self):
        edges = [(0, 1, 1), (1, 2, -2), (2, 1, -1)]
        with self.assertRaises(ValueError):
            practice.bellman_ford(3, edges, 0)
        with self.assertRaises(ValueError):
            practice.bellman_ford(1, [(0, 0, -1)], 0)


class HasNegativeCycle(unittest.TestCase):
    def test_no_cycle_and_zero_cycle(self):
        self.assertFalse(practice.has_negative_cycle(0, []))
        self.assertFalse(practice.has_negative_cycle(3, [(0, 1, 2), (1, 2, -1), (2, 0, -1)]))
        self.assertFalse(practice.has_negative_cycle(3, [(0, 1, 5), (1, 2, -2)]))

    def test_reachable_and_disconnected_cycles(self):
        self.assertTrue(practice.has_negative_cycle(3, [(0, 1, 1), (1, 2, -2), (2, 1, -1)]))
        self.assertTrue(practice.has_negative_cycle(4, [(0, 1, 2), (2, 3, -2), (3, 2, 1)]))
        self.assertTrue(practice.has_negative_cycle(2, [(1, 1, -5)]))


class FloydWarshall(unittest.TestCase):
    def test_all_pairs_with_negative_edges(self):
        inf = float("inf")
        edges = [(0, 1, 3), (1, 2, -2), (2, 0, 4)]
        expected = [
            [0, 3, 1],
            [2, 0, -2],
            [4, 7, 0],
        ]
        self.assertEqual(practice.floyd_warshall(3, edges), expected)
        self.assertEqual(practice.floyd_warshall(2, [(0, 1, 5)]), [[0, 5], [inf, 0]])

    def test_parallel_edges_and_positive_self_loop(self):
        edges = [(0, 1, 10), (0, 1, 2), (0, 0, 5)]
        self.assertEqual(practice.floyd_warshall(2, edges), [[0, 2], [float("inf"), 0]])

    def test_negative_cycle_raises(self):
        with self.assertRaises(ValueError):
            practice.floyd_warshall(3, [(0, 1, 3), (1, 2, -2), (2, 0, -2)])
        with self.assertRaises(ValueError):
            practice.floyd_warshall(2, [(1, 1, -1)])


if __name__ == "__main__":
    unittest.main()
