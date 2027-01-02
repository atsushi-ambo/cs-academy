def longest_common_subsequence(a, b):
    """Return the length of the longest common subsequence of sequences a and b.

    Works on strings, lists, or tuples without modifying the inputs.

    Examples:
        longest_common_subsequence("abcde", "ace") -> 3
        longest_common_subsequence([1, 4, 2, 5], [4, 2, 3, 5]) -> 3
        longest_common_subsequence("", "abc") -> 0
    """
    raise NotImplementedError("Implement longest_common_subsequence")


def edit_distance(source, target):
    """Return the Levenshtein edit distance between source and target.

    Allowed operations (each cost 1): insert, delete, or replace one character.

    Examples:
        edit_distance("kitten", "sitting") -> 3
        edit_distance("flaw", "lawn") -> 2
        edit_distance("", "abc") -> 3
    """
    raise NotImplementedError("Implement edit_distance")


def longest_increasing_subsequence(nums):
    """Return the length of the longest strictly increasing subsequence in nums.

    Aim for O(n log n) time using bisect_left on a patience-sorting tails array.

    Examples:
        longest_increasing_subsequence([10, 9, 2, 5, 3, 7, 101, 18]) -> 4
        longest_increasing_subsequence([2, 2, 2]) -> 1
        longest_increasing_subsequence([]) -> 0
    """
    raise NotImplementedError("Implement longest_increasing_subsequence")
