# Practice solutions

## `halvings`

Each pass halves n, so the loop runs about log₂ n times. For 10 ** 18 that is only 59 passes.
Time is O(log n) and extra space is O(1).

## `int_log2`

Grow a power of two until the next doubling would be larger than n. The loop checks `power * 2 <= n` before it doubles,
so it stops on the largest power that still fits. Time is O(log n) and extra space is O(1).
It gives the same answer as `halvings`, reached from the other direction.

## `levels_needed`

A binary tree with h levels holds at most 2 ** h - 1 nodes. A perfect binary tree reaches that capacity. Add levels until the capacity reaches the node count.
The capacity of the next level is `capacity * 2 + 1`. Time is O(log count) and extra space is O(1).

## Next practice

LeetCode Explore: Binary Search. Problem names: Power of Two, Number of Digits, Sqrt(x), Binary Search.
