def fenwick_range_sums(values, ops):
    """Process point-add and inclusive range-sum queries using a Fenwick tree (BIT).

    Args:
        values: Initial list of numeric values (0-based indexing).
        ops: Sequence of operations, each either:
            - ("add", idx, delta): add delta to element at 0-based idx
            - ("sum", left, right): append sum(values[left..right]) inclusive

    Returns:
        List of answers for every "sum" operation in order.
    """
    raise NotImplementedError("Implement fenwick_range_sums")


def segment_tree_range_min(values, ops):
    """Process point-set and inclusive range-minimum queries using a segment tree.

    Args:
        values: Initial list of numeric values (0-based indexing).
        ops: Sequence of operations, each either:
            - ("set", idx, val): replace element at 0-based idx with val
            - ("min", left, right): append min(values[left..right]) inclusive

    Returns:
        List of answers for every "min" operation in order.
    """
    raise NotImplementedError("Implement segment_tree_range_min")


def count_inversions(nums):
    """Return the number of inversion pairs (i < j and nums[i] > nums[j]) in O(n log n).

    Should handle duplicates, negative numbers, empty lists, and large integers cleanly.

    Examples:
        count_inversions([3, 1, 2]) -> 2
        count_inversions([2, 2, 1, 2]) -> 2
        count_inversions([1, 2, 3]) -> 0
    """
    raise NotImplementedError("Implement count_inversions")
