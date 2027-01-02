# Solutions for Sequence Dynamic Programming: LCS, Edit Distance, and LIS

## `longest_common_subsequence`

Swap `a` and `b` when `len(a) < len(b)` so the rolling array `dp` uses O(min(m, n)) space. For each element `x` in `a`, maintain `prev` as the diagonal value `dp[i-1][j-1]` from the previous row before overwriting `dp[j]`. On a match set `dp[j] = prev + 1`; otherwise keep the better of `dp[j]` (skip `x`) and `dp[j - 1]` (skip `y`).

## `edit_distance`

Because Levenshtein distance is symmetric, swap inputs when `len(source) < len(target)` to minimize row length. Initialize `prev = [0, 1, ..., n]` for transforming the empty prefix into prefixes of `target`, and start each row `curr` with `curr[0] = i`. Matching characters copy the diagonal `prev[j - 1]` at cost `0`; mismatches take `1 + min(prev[j], curr[j - 1], prev[j - 1])` (delete, insert, or replace).

## `longest_increasing_subsequence`

Import `bisect` locally inside the function so it remains self-contained. Maintain a sorted `tails` list where `tails[k]` is the minimum possible tail of a strictly increasing subsequence of length `k + 1`. Use `bisect.bisect_left(tails, x)` so duplicate values overwrite an equal entry instead of extending `tails`, running in O(n log n) time and O(n) space.
