import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class EdmondsKarpMaxFlow(unittest.TestCase):
    def test_classic_network(self):
        # Classic 4-node network where greedy middle edge needs reverse cancellation
        edges = [
            (0, 1, 100),
            (0, 2, 100),
            (1, 2, 1),
            (1, 3, 100),
            (2, 3, 100),
        ]
        self.assertEqual(practice.edmonds_karp_max_flow(4, edges, 0, 3), 200)

    def test_clrs_six_node_network(self):
        edges = [
            (0, 1, 16), (0, 2, 13),
            (1, 2, 10), (1, 3, 12),
            (2, 1, 4), (2, 4, 14),
            (3, 2, 9), (3, 5, 20),
            (4, 3, 7), (4, 5, 4),
        ]
        self.assertEqual(practice.edmonds_karp_max_flow(6, edges, 0, 5), 23)

    def test_parallel_edges_and_self_loops(self):
        edges = [
            (0, 1, 4),
            (0, 1, 6),
            (1, 1, 50),
            (1, 2, 7),
            (0, 2, 0),
        ]
        self.assertEqual(practice.edmonds_karp_max_flow(3, edges, 0, 2), 7)

    def test_disconnected_and_same_source_sink(self):
        self.assertEqual(practice.edmonds_karp_max_flow(4, [(0, 1, 5), (2, 3, 5)], 0, 3), 0)
        self.assertEqual(practice.edmonds_karp_max_flow(3, [(0, 1, 5)], 1, 1), 0)
        self.assertEqual(practice.edmonds_karp_max_flow(0, [], 0, 0), 0)

    def test_reverse_edge_cancellation_required(self):
        # Unique initial shortest path 0->1->2->5 (length 3) must be canceled via reverse edge 2->1
        edges = [
            (0, 1, 1), (1, 2, 1), (2, 5, 1),
            (0, 3, 1), (3, 7, 1), (7, 2, 1),
            (1, 4, 1), (4, 6, 1), (6, 5, 1),
        ]
        self.assertEqual(practice.edmonds_karp_max_flow(8, edges, 0, 5), 2)


class MaxBipartiteMatching(unittest.TestCase):
    def test_perfect_matching(self):
        pairs = [(0, 0), (0, 1), (1, 1), (2, 2)]
        self.assertEqual(practice.max_bipartite_matching(3, 3, pairs), 3)

    def test_requires_augmenting_reroute(self):
        # Greedy match (0,0), (1,1) can be improved to size 3 by rerouting via left 0 -> right 1
        pairs = [(0, 0), (0, 1), (1, 0), (2, 1), (2, 2)]
        self.assertEqual(practice.max_bipartite_matching(3, 3, pairs), 3)

    def test_duplicate_pairs_deduplicated(self):
        pairs = [(0, 0), (0, 0), (0, 0), (1, 0), (1, 0)]
        self.assertEqual(practice.max_bipartite_matching(2, 1, pairs), 1)

    def test_bottleneck_and_empty(self):
        pairs = [(0, 0), (1, 0), (2, 0), (3, 0)]
        self.assertEqual(practice.max_bipartite_matching(4, 2, pairs), 1)
        self.assertEqual(practice.max_bipartite_matching(0, 3, []), 0)
        self.assertEqual(practice.max_bipartite_matching(3, 0, []), 0)
        self.assertEqual(practice.max_bipartite_matching(3, 3, []), 0)


class MinCutEdges(unittest.TestCase):
    def test_classic_min_cut(self):
        edges = [
            (0, 1, 10),
            (0, 2, 5),
            (1, 3, 4),
            (2, 3, 8),
        ]
        # Bottleneck edges are (1, 3) with cap 4 and (0, 2) with cap 5 (total 9)
        self.assertEqual(practice.min_cut_edges(4, edges, 0, 3), [(0, 2), (1, 3)])

    def test_six_node_min_cut_equals_max_flow(self):
        edges = [
            (0, 1, 16), (0, 2, 13),
            (1, 2, 10), (1, 3, 12),
            (2, 1, 4), (2, 4, 14),
            (3, 2, 9), (3, 5, 20),
            (4, 3, 7), (4, 5, 4),
        ]
        cut = practice.min_cut_edges(6, edges, 0, 5)
        cap_sum = sum(c for u, v, c in edges if (u, v) in cut)
        self.assertEqual(cap_sum, 23)
        self.assertEqual(cut, [(1, 3), (4, 3), (4, 5)])

    def test_parallel_edges_deduplicated_and_zero_ignored(self):
        edges = [
            (0, 1, 3),
            (0, 1, 4),
            (0, 0, 99),
            (0, 2, 0),
            (1, 2, 10),
        ]
        self.assertEqual(practice.min_cut_edges(3, edges, 0, 2), [(0, 1)])

    def test_disconnected_and_reverse_edges_excluded(self):
        # Edge (2, 1) goes from T to S and must NOT appear in S->T cut
        edges = [
            (0, 1, 3),
            (1, 3, 10),
            (2, 1, 5),
        ]
        self.assertEqual(practice.min_cut_edges(4, edges, 0, 3), [(0, 1)])
        self.assertEqual(practice.min_cut_edges(3, [(0, 1, 5)], 0, 2), [])
        self.assertEqual(practice.min_cut_edges(3, [(0, 1, 5)], 0, 0), [])


if __name__ == "__main__":
    unittest.main()
