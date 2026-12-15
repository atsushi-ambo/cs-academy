# Practice solutions

## `max_window_sum`

Compute the initial sum of `nums[:k]`, then slide one index at a time by adding `nums[i]` and subtracting `nums[i - k]`. Time is O(n) and extra space is O(1).

## `longest_unique_substring`

Store each character's most recent index in a dictionary. When a duplicate appears inside the current window (`last_seen[ch] >= left`), jump `left` directly to `last_seen[ch] + 1`. Time is O(n) and space is O(min(n, alphabet)).

## `min_subarray_len`

Because all elements are positive, expanding `right` increases `total` and shrinking `left` decreases `total`. Shrink as far as possible whenever `total >= target` to record the shortest valid window in O(n) time and O(1) space.
