# Practice solutions

## `two_sum_closest`

Use opposite-end two pointers on the sorted array. Comparing `abs(s - target)` tracks the closest sum (breaking ties in favor of the smaller sum), moving `left += 1` when `s < target` and `right -= 1` when `s > target`. Time is O(n) and space is O(1).

## `max_k_distinct_len`

Maintain a variable-size sliding window with a character-count dictionary. Expand `right`, and whenever `len(counts) > k`, shrink `left` until at most `k` distinct characters remain. Time is O(n) and space is O(k).

## `longest_zero_sum_subarray`

Store the earliest index where each running prefix sum appears, seeded with `{0: -1}`. Whenever a prefix sum repeats at index `i`, the subarray `(first[total] + 1)..i` sums to 0 with length `i - first[total]`. Time is O(n) and space is O(n).

## `next_smaller_distances`

Maintain a monotonic increasing stack of indices. Whenever `x < nums[stack[-1]]`, pop `prev` and record `dist[prev] = i - prev`. Time is O(n) and space is O(n).

## `min_arrows_to_burst`

Sort closed intervals by their right endpoint `e`. Place a point at `pos = e` whenever the next interval starts strictly after `pos` (`s > pos`). Time is O(n log n) and space is O(n).
