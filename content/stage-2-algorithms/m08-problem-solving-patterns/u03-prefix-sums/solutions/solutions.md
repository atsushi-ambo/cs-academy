# Practice solutions

## `range_sums`

Build a 1-padded `prefix` array in O(n) time so each inclusive query `(left, right)` is answered in O(1) as `prefix[right + 1] - prefix[left]`. Total time is O(n + q) and extra space is O(n).

## `pivot_index`

Precompute `total = sum(nums)` once, then track `left` in a single pass. At index `i`, the right sum is `total - left - nums[i]`. Time is O(n) and extra space is O(1).

## `count_subarrays_with_sum`

Maintain a running prefix sum `total` and a frequency map `seen` initialized to `{0: 1}`. Each prior occurrence of `total - k` gives a subarray summing to `k`. Time is O(n) and space is O(n), working seamlessly with negative numbers and zeros.
