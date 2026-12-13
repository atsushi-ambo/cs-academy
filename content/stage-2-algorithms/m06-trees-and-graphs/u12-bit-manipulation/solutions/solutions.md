# Solutions

## `single_number`

XOR all values starting from `0`. Every duplicate pair satisfies `x ^ x == 0`, leaving the single unique value in O(n) time and O(1) space.

## `count_set_bits`

Repeatedly clear the lowest set bit with `n &= n - 1` and increment `count`. Runs in O(popcount(n)) iterations.

## `subsets_with_sum`

Iterate `mask` over `0 .. (1 << len(nums)) - 1`, sum elements whose bit is set, and count matches with `target`. Time is O(k * 2^k) and space is O(1).
