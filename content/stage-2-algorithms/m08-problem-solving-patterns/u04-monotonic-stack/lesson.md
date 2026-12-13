# Monotonic stack

A **monotonic stack** maintains elements (stored as **indices**) in either
strictly increasing or decreasing order of their values. Whenever a new element
violates that order, popping resolves the waiting elements in `O(n)` total time.

## 1. Monotonic decreasing stack (Next Greater / Daily Temperatures)

```python
ans = [-1] * len(nums)
stack = []
for i, x in enumerate(nums):
    while stack and nums[stack[-1]] < x:
        ans[stack.pop()] = x
    stack.append(i)
```

Every index is pushed once and popped at most once, so total work is `O(n)`.

## 2. Monotonic increasing stack (Largest Rectangle in Histogram)

When a shorter bar `h` arrives, every taller bar on the stack cannot extend
past `i`. Its left boundary is `stack[-1] + 1` (or `0` if the stack is now
empty), so its maximum rectangle has area `height * (i - left)`. Appending a
sentinel `0` flushes all remaining bars cleanly.
