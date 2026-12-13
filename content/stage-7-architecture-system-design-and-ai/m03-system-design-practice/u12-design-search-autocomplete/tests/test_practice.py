import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class AggregateQueries(unittest.TestCase):
    def test_normalizes_and_filters(self):
        logs = [" Python ", "python", "PyTest", "", "   ", "pytest", "go"]
        self.assertEqual(practice.aggregate_queries(logs, min_count=2), {"python": 2, "pytest": 2})
        self.assertEqual(practice.aggregate_queries(logs, min_count=1)["go"], 1)

    def test_invalid_min_count(self):
        with self.assertRaises(ValueError):
            practice.aggregate_queries(["a"], min_count=0)


class BuildPrefixTrie(unittest.TestCase):
    def test_top_k_ordering(self):
        trie = practice.build_prefix_trie({"car": 10, "cap": 10, "cat": 5, "cab": 1}, k=2)
        c_node = trie["children"]["c"]
        self.assertEqual(c_node["top"], ["cap", "car"])
        ca_node = c_node["children"]["a"]
        self.assertEqual(ca_node["top"], ["cap", "car"])
        cat_node = ca_node["children"]["t"]
        self.assertEqual(cat_node["top"], ["cat"])

    def test_invalid_k(self):
        with self.assertRaises(ValueError):
            practice.build_prefix_trie({"a": 1}, k=0)


class Autocomplete(unittest.TestCase):
    def test_prefix_lookup(self):
        trie = {
            "children": {
                "p": {
                    "children": {
                        "y": {"children": {}, "top": ["python", "pytest"]},
                    },
                    "top": ["python", "pytest", "pip"],
                }
            },
            "top": [],
        }
        self.assertEqual(practice.autocomplete(trie, "PY"), ["python", "pytest"])
        self.assertEqual(practice.autocomplete(trie, "p"), ["python", "pytest", "pip"])
        self.assertEqual(practice.autocomplete(trie, "z"), [])
        self.assertEqual(practice.autocomplete(trie, "   "), [])
