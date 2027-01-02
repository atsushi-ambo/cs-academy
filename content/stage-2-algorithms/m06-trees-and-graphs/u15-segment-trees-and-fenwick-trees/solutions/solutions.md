# Solutions for Range Queries at Scale: Fenwick Trees and Segment Trees

## `fenwick_range_sums`

Construct a 1-based Fenwick array `bit` of length `n + 1` in O(n) by adding each element to `bit[i]` and forwarding `bit[i]` to its immediate parent `i + (i & -i)`. Point additions climb upward with `i += i & -i`, and prefix queries step downward with `k -= k & -k`. Each inclusive `("sum", left, right)` query returns `prefix(right + 1) - prefix(left)`.

## `segment_tree_range_min`

Store leaves at `tree[n .. 2n - 1]` and internal minimums at `tree[1 .. n - 1]`. Point updates overwrite leaf `idx + n` and recompute ancestors upward via `pos >>= 1`. Each inclusive `("min", left, right)` query walks the half-open interval `[left + n, right + n + 1)`, folding boundary odd nodes in O(log n) time.

## `count_inversions`

Coordinate-compress distinct values to 1-based ranks `1..m` so negative values and large integers fit in a compact Fenwick tree. Scanning left to right, query how many previously seen values have rank `<= rank(val)`; subtracting that from `seen` yields the count of strictly greater earlier elements. Increment the Fenwick tree at `rank(val)` and accumulate the total in O(n log n) time.
