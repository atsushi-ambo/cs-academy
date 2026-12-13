def next_greater_elements(nums):
    """Return the next strictly greater element to the right for each item, or -1."""
    ans = [-1] * len(nums)
    stack = []
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            ans[stack.pop()] = x
        stack.append(i)
    return ans


def daily_temperatures(temps):
    """Return days until a strictly warmer temperature for each day, or 0."""
    wait = [0] * len(temps)
    stack = []
    for i, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            prev = stack.pop()
            wait[prev] = i - prev
        stack.append(i)
    return wait


def largest_rectangle_area(heights):
    """Return the maximum rectangular area in a histogram."""
    stack = []
    best = 0
    for i, h in enumerate(heights + [0]):
        while stack and heights[stack[-1]] > h:
            height = heights[stack.pop()]
            left = stack[-1] + 1 if stack else 0
            area = height * (i - left)
            if area > best:
                best = area
        stack.append(i)
    return best
