def two_sum_closest(nums, target):
    """Return the pair sum in sorted nums closest to target (tie-break smaller), or None."""
    if len(nums) < 2:
        return None
    left, right = 0, len(nums) - 1
    best = nums[left] + nums[right]
    while left < right:
        s = nums[left] + nums[right]
        if abs(s - target) < abs(best - target) or (
            abs(s - target) == abs(best - target) and s < best
        ):
            best = s
        if s < target:
            left += 1
        elif s > target:
            right -= 1
        else:
            return s
    return best


def max_k_distinct_len(s, k):
    """Return length of longest substring with at most k distinct characters."""
    if k <= 0 or not s:
        return 0
    counts = {}
    left = 0
    best = 0
    for right, ch in enumerate(s):
        counts[ch] = counts.get(ch, 0) + 1
        while len(counts) > k:
            old = s[left]
            counts[old] -= 1
            if counts[old] == 0:
                del counts[old]
            left += 1
        length = right - left + 1
        if length > best:
            best = length
    return best


def longest_zero_sum_subarray(nums):
    """Return length of longest contiguous subarray summing to 0."""
    first = {0: -1}
    total = 0
    best = 0
    for i, x in enumerate(nums):
        total += x
        if total in first:
            length = i - first[total]
            if length > best:
                best = length
        else:
            first[total] = i
    return best


def next_smaller_distances(nums):
    """Return distance to first strictly smaller element to the right, or 0."""
    dist = [0] * len(nums)
    stack = []
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] > x:
            prev = stack.pop()
            dist[prev] = i - prev
        stack.append(i)
    return dist


def min_arrows_to_burst(intervals):
    """Return minimum number of points needed to hit every closed interval [start, end]."""
    if not intervals:
        return 0
    ordered = sorted(intervals, key=lambda x: x[1])
    arrows = 0
    pos = None
    for s, e in ordered:
        if pos is None or s > pos:
            arrows += 1
            pos = e
    return arrows
