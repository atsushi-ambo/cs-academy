import sys
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class BuildTrie(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(practice.build_trie([]), {})

    def test_shared_prefixes(self):
        words = ["cat", "car", "ca"]
        orig = list(words)
        trie = practice.build_trie(words)
        self.assertEqual(words, orig)
        self.assertEqual(
            trie,
            {"c": {"a": {"$": True, "t": {"$": True}, "r": {"$": True}}}},
        )

    def test_empty_string(self):
        self.assertEqual(practice.build_trie([""]), {"$": True})


class Autocomplete(unittest.TestCase):
    def setUp(self):
        self.trie = {
            "a": {
                "p": {
                    "p": {"$": True, "l": {"e": {"$": True}}},
                    "t": {"$": True},
                }
            },
            "b": {"a": {"t": {"$": True}}},
        }

    def test_all_matches_sorted(self):
        orig = deepcopy(self.trie)
        self.assertEqual(practice.autocomplete(self.trie, "ap"), ["app", "apple", "apt"])
        self.assertEqual(self.trie, orig)

    def test_limit(self):
        self.assertEqual(practice.autocomplete(self.trie, "ap", limit=2), ["app", "apple"])
        self.assertEqual(practice.autocomplete(self.trie, "ap", limit=0), [])

    def test_missing_prefix(self):
        self.assertEqual(practice.autocomplete(self.trie, "z"), [])

    def test_empty_prefix(self):
        self.assertEqual(practice.autocomplete(self.trie, ""), ["app", "apple", "apt", "bat"])


class CountPrefixMatches(unittest.TestCase):
    def test_basic_and_duplicates(self):
        words = ["app", "apple", "app", "apt", "bat"]
        prefixes = ["ap", "app", "b", "c", ""]
        orig_w = list(words)
        orig_p = list(prefixes)
        self.assertEqual(
            practice.count_prefix_matches(words, prefixes),
            {"ap": 3, "app": 2, "b": 1, "c": 0, "": 4},
        )
        self.assertEqual(words, orig_w)
        self.assertEqual(prefixes, orig_p)

    def test_empty_words(self):
        self.assertEqual(practice.count_prefix_matches([], ["", "a"]), {"": 0, "a": 0})
