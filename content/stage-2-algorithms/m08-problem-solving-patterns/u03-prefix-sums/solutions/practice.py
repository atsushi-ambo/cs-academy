def range_sums(nums, queries):
    """Return inclusive range sums for each (left, right) pair in queries."""
    prefix = [0]
    for x in nums:
        prefix.append(prefix[-1] + x)
    return [prefix[right + 1] - prefix[left] for left, right in queries]


def pivot_index(nums):
    """Return leftmost index where left sum equals right sum, or -1."""
    total = sum(nums)
    left = 0
    for i, x in enumerate(nums):
        if left == total - left - x:
            return i
        left += x
    return -1


def count_subarrays_with_sum(nums, k):
    """Return count of contiguous subarrays summing to k."""
    seen = {0: 1}
    total = 0
    count = 0
    for x in nums:
        total += x
        count += seen.get(total - k, 0)
        seen[total] = seen.get(total, 0) + 1
    return count
