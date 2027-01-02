import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ComposePipeline(unittest.TestCase):
    def test_empty_returns_identity(self):
        identity = practice.compose_pipeline([])
        self.assertEqual(identity(42), 42)
        self.assertEqual(identity("cs61a"), "cs61a")

    def test_single_function(self):
        pipe = practice.compose_pipeline([lambda x: x * 3])
        self.assertEqual(pipe(7), 21)

    def test_left_to_right_order(self):
        pipe = practice.compose_pipeline([
            lambda x: x + 3,
            lambda x: x * 2,
            lambda x: x - 1,
        ])
        self.assertEqual(pipe(5), 15)

    def test_string_pipeline_and_snapshot(self):
        funcs = [str.strip, str.lower, lambda s: s.replace(" ", "-")]
        pipe = practice.compose_pipeline(funcs)
        funcs.clear()
        self.assertEqual(pipe("  Hello CS 61A  "), "hello-cs-61a")
        gen_pipe = practice.compose_pipeline(f for f in [lambda x: x + 1, lambda x: x * 10])
        self.assertEqual(gen_pipe(2), 30)
        self.assertEqual(gen_pipe(4), 50)


class CountPartitions(unittest.TestCase):
    def test_base_cases(self):
        self.assertEqual(practice.count_partitions(0, 0), 1)
        self.assertEqual(practice.count_partitions(0, 5), 1)
        self.assertEqual(practice.count_partitions(-3, 2), 0)
        self.assertEqual(practice.count_partitions(4, 0), 0)
        self.assertEqual(practice.count_partitions(4, -1), 0)

    def test_small_values(self):
        self.assertEqual(practice.count_partitions(1, 1), 1)
        self.assertEqual(practice.count_partitions(4, 2), 3)
        self.assertEqual(practice.count_partitions(5, 5), 7)
        self.assertEqual(practice.count_partitions(6, 4), 9)

    def test_larger_partition_fast(self):
        self.assertEqual(practice.count_partitions(10, 10), 42)
        self.assertEqual(practice.count_partitions(30, 30), 5604)


class TreeMapSum(unittest.TestCase):
    def test_none_and_single_node(self):
        self.assertEqual(practice.tree_map_sum(None, lambda x: x * 2), 0)
        self.assertEqual(practice.tree_map_sum({"value": 5}, lambda x: x * x), 25)

    def test_nested_tree(self):
        tree = {
            "value": 3,
            "children": [
                {"value": 2},
                {"value": 5, "children": [{"value": 4}, {"value": 1}]},
                {"value": 6, "children": []},
            ],
        }
        self.assertEqual(practice.tree_map_sum(tree, lambda x: x), 21)
        self.assertEqual(practice.tree_map_sum(tree, lambda x: x * 2), 42)

    def test_string_values(self):
        tree = {
            "value": "root",
            "children": [{"value": "ab"}, {"value": "hello"}],
        }
        self.assertEqual(practice.tree_map_sum(tree, len), 11)


if __name__ == "__main__":
    unittest.main()
