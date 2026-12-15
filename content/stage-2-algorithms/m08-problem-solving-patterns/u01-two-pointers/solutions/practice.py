def two_sum_sorted(nums, target):
    """Return (left, right) indices in sorted nums summing to target, or None."""
    left, right = 0, len(nums) - 1
    while left < right:
        total = nums[left] + nums[right]
        if total == target:
            return (left, right)
        if total < target:
            left += 1
        else:
            right -= 1
    return None


def dedup_sorted(nums):
    """Return a new list with duplicates removed from a sorted list."""
    if not nums:
        return []
    result = [nums[0]]
    for fast in range(1, len(nums)):
        if nums[fast] != result[-1]:
            result.append(nums[fast])
    return result


def max_water_area(heights):
    """Return the maximum water area between any two vertical lines."""
    left, right = 0, len(heights) - 1
    best = 0
    while left < right:
        height = heights[left] if heights[left] < heights[right] else heights[right]
        area = height * (right - left)
        if area > best:
            best = area
        if heights[left] < heights[right]:
            left += 1
        else:
            right -= 1
    return best
