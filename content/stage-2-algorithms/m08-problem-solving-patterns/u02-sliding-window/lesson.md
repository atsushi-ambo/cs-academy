# Sliding window

A **sliding window** maintains a contiguous slice `[left..right]` and updates
its summary state incrementally as `right` advances and `left` shrinks.

## 1. Fixed-size window

When the window length `k` is constant, compute the first window once, then
update each step in `O(1)`:

```python
window += nums[i] - nums[i - k]
```

## 2. Variable-size window

When you want the longest or shortest contiguous subarray satisfying a
condition:

1. Expand `right` and update the window state (sum, frequency map, or set).
2. While the constraint is violated (or satisfied, for shortest-window problems),
   shrink `left`.
3. Update the best answer.

Because both `left` and `right` only move right, each element enters and leaves
the window at most once—giving `O(n)` total time.

## 3. Preconditions

Variable-size sum windows rely on **non-negative numbers** so shrinking always
reduces the sum. When negative numbers are present, switch to **prefix sums + a
hash map**.
