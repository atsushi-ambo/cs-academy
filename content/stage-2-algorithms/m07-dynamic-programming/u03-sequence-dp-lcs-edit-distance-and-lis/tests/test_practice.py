import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class LongestCommonSubsequence(unittest.TestCase):
    def test_empty_and_no_match(self):
        self.assertEqual(practice.longest_common_subsequence("", "abc"), 0)
        self.assertEqual(practice.longest_common_subsequence("abc", ""), 0)
        self.assertEqual(practice.longest_common_subsequence("abc", "def"), 0)

    def test_strings(self):
        self.assertEqual(practice.longest_common_subsequence("abcde", "ace"), 3)
        self.assertEqual(practice.longest_common_subsequence("abc", "abc"), 3)
        self.assertEqual(practice.longest_common_subsequence("abcbdab", "bdcaba"), 4)

    def test_lists_and_swapped_lengths(self):
        self.assertEqual(practice.longest_common_subsequence([1, 4, 2, 5], [4, 2, 3, 5]), 3)
        self.assertEqual(practice.longest_common_subsequence("ag", "xaygz"), 2)


class EditDistance(unittest.TestCase):
    def test_empty_strings(self):
        self.assertEqual(practice.edit_distance("", ""), 0)
        self.assertEqual(practice.edit_distance("", "abc"), 3)
        self.assertEqual(practice.edit_distance("abcd", ""), 4)

    def test_classic_examples(self):
        self.assertEqual(practice.edit_distance("same", "same"), 0)
        self.assertEqual(practice.edit_distance("cat", "cut"), 1)
        self.assertEqual(practice.edit_distance("flaw", "lawn"), 2)
        self.assertEqual(practice.edit_distance("kitten", "sitting"), 3)
        self.assertEqual(practice.edit_distance("ab", "ba"), 2)

    def test_longer_mismatch(self):
        self.assertEqual(practice.edit_distance("intention", "execution"), 5)


class LongestIncreasingSubsequence(unittest.TestCase):
    def test_empty_and_single(self):
        self.assertEqual(practice.longest_increasing_subsequence([]), 0)
        self.assertEqual(practice.longest_increasing_subsequence([7]), 1)

    def test_duplicates_and_decreasing(self):
        self.assertEqual(practice.longest_increasing_subsequence([2, 2, 2]), 1)
        self.assertEqual(practice.longest_increasing_subsequence([9, 7, 5, 3, 1]), 1)
        self.assertEqual(practice.longest_increasing_subsequence([4, 4, 4, 5, 5]), 2)

    def test_classic_and_scale(self):
        self.assertEqual(practice.longest_increasing_subsequence([10, 9, 2, 5, 3, 7, 101, 18]), 4)
        self.assertEqual(practice.longest_increasing_subsequence([3, 5, 1, 6]), 3)
        big = [(i * 37) % 10007 for i in range(3000)]
        self.assertGreater(practice.longest_increasing_subsequence(big), 50)
        self.assertEqual(practice.longest_increasing_subsequence(list(range(5000))), 5000)


if __name__ == "__main__":
    unittest.main()
