import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class BuildLps(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(practice.build_lps(""), [])
        self.assertEqual(practice.build_lps("a"), [0])
        self.assertEqual(practice.build_lps("ababaca"), [0, 0, 1, 2, 3, 0, 1])
        self.assertEqual(practice.build_lps("aabaaac"), [0, 1, 0, 1, 2, 2, 0])


class KmpSearch(unittest.TestCase):
    def test_overlaps_and_edges(self):
        self.assertEqual(practice.kmp_search("ababa", "aba"), [0, 2])
        self.assertEqual(practice.kmp_search("aaaa", "aa"), [0, 1, 2])
        self.assertEqual(practice.kmp_search("abc", ""), [])
        self.assertEqual(practice.kmp_search("ab", "abc"), [])
        self.assertEqual(practice.kmp_search("a" * 2000 + "b", "a" * 100 + "b"), [1900])


class RabinKarpSearch(unittest.TestCase):
    def test_overlaps_and_edges(self):
        self.assertEqual(practice.rabin_karp_search("ababa", "aba"), [0, 2])
        self.assertEqual(practice.rabin_karp_search("aaaa", "aa"), [0, 1, 2])
        self.assertEqual(practice.rabin_karp_search("abc", ""), [])
        self.assertEqual(practice.rabin_karp_search("ab", "abc"), [])
        self.assertEqual(practice.rabin_karp_search("hello world hello", "hello"), [0, 12])
