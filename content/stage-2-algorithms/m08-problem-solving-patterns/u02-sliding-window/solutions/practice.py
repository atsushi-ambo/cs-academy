def max_window_sum(nums, k):
    """Return the maximum sum of any contiguous subarray of length k, or None."""
    if k <= 0 or k > len(nums):
        return None
    window = sum(nums[:k])
    best = window
    for i in range(k, len(nums)):
        window += nums[i] - nums[i - k]
        if window > best:
            best = window
    return best


def longest_unique_substring(s):
    """Return the length of the longest substring without repeating characters."""
    last_seen = {}
    left = 0
    best = 0
    for right, ch in enumerate(s):
        if ch in last_seen and last_seen[ch] >= left:
            left = last_seen[ch] + 1
        last_seen[ch] = right
        length = right - left + 1
        if length > best:
            best = length
    return best


def min_subarray_len(target, nums):
    """Return minimal length of contiguous subarray with sum >= target, or 0."""
    left = 0
    total = 0
    best = len(nums) + 1
    for right, x in enumerate(nums):
        total += x
        while total >= target:
            length = right - left + 1
            if length < best:
                best = length
            total -= nums[left]
            left += 1
    return 0 if best == len(nums) + 1 else best
