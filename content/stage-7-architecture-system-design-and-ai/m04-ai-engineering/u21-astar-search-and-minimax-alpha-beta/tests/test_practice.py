import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class AstarGrid(unittest.TestCase):
    def test_open_grid_shortest_path(self):
        grid = [
            [0, 0, 0],
            [0, 0, 0],
            [0, 0, 0],
        ]
        path = practice.astar_grid(grid, (0, 0), (2, 2))
        self.assertEqual(path[0], (0, 0))
        self.assertEqual(path[-1], (2, 2))
        self.assertEqual(len(path), 5)

    def test_detour_around_walls(self):
        grid = [
            [0, 1, 0, 0, 0],
            [0, 1, 0, 1, 0],
            [0, 0, 0, 1, 0],
        ]
        path = practice.astar_grid(grid, (0, 0), (2, 4))
        self.assertEqual(path[0], (0, 0))
        self.assertEqual(path[-1], (2, 4))
        self.assertEqual(len(path), 11)
        for (r1, c1), (r2, c2) in zip(path, path[1:]):
            self.assertEqual(abs(r1 - r2) + abs(c1 - c2), 1)
            self.assertEqual(grid[r2][c2], 0)

    def test_unreachable_and_blocked(self):
        wall = [
            [0, 1, 0],
            [0, 1, 0],
        ]
        self.assertEqual(practice.astar_grid(wall, (0, 0), (0, 2)), [])
        self.assertEqual(practice.astar_grid(wall, (0, 1), (0, 2)), [])
        self.assertEqual(practice.astar_grid(wall, (0, 0), (1, 1)), [])
        self.assertEqual(practice.astar_grid(wall, (-1, 0), (0, 2)), [])
        self.assertEqual(practice.astar_grid([], (0, 0), (0, 0)), [])

    def test_start_equals_goal(self):
        self.assertEqual(practice.astar_grid([[0]], (0, 0), (0, 0)), [(0, 0)])


class MinimaxValue(unittest.TestCase):
    def test_leaf(self):
        self.assertEqual(practice.minimax_value(7, True), 7)
        self.assertEqual(practice.minimax_value(-3.5, False), -3.5)

    def test_two_ply_max_root(self):
        tree = [[3, 12, 8], [2, 4, 6], [14, 5, 2]]
        self.assertEqual(practice.minimax_value(tree, True), 3)

    def test_two_ply_min_root(self):
        tree = [[1, 9], [6, 4], [7, 2]]
        self.assertEqual(practice.minimax_value(tree, False), 6)

    def test_three_ply_tree(self):
        tree = [[[1, 4], [2, 3]], [[5, 0], [8, 6]]]
        self.assertEqual(practice.minimax_value(tree, True), 5)
        self.assertEqual(practice.minimax_value(tree, False), 2)


class AlphabetaCount(unittest.TestCase):
    def test_leaf(self):
        self.assertEqual(practice.alphabeta_count(4, True), (4, 1))
        self.assertEqual(practice.alphabeta_count(-2, False), (-2, 1))

    def test_prunes_ordered_tree_and_matches_minimax(self):
        tree = [[5, 9, 7], [2, 8, 6], [4, 1, 3]]
        val, leaves = practice.alphabeta_count(tree, True)
        self.assertEqual(val, 5)
        self.assertEqual(leaves, 5)
        self.assertLess(leaves, 9)

    def test_min_root_pruning(self):
        tree = [[1, 9], [6, 4], [7, 2]]
        val, leaves = practice.alphabeta_count(tree, False)
        self.assertEqual(val, 6)
        self.assertLessEqual(leaves, 6)

    def test_deeper_tree_matches_minimax(self):
        tree = [[[3, 5], [6, 9]], [[1, 2], [0, -1]]]
        val, leaves = practice.alphabeta_count(tree, True)
        self.assertEqual(val, 5)
        self.assertLess(leaves, 8)


if __name__ == "__main__":
    unittest.main()
