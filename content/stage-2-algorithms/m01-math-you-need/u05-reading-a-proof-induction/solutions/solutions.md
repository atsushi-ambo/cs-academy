# Practice solutions

## `sum_first_n`

By induction, `1 + 2 + ... + n = n * (n + 1) // 2`. Using integer division computes the exact result in O(1) time even for huge `n` like `10**12`.

## `sum_first_odds`

Adding the `(k + 1)`-th odd number `2k + 1` to `k^2` yields `(k + 1)^2`. Thus the closed form is `n * n` in O(1) time.

## `first_counterexample`

Check each `n` from `0` to `limit` with trial division up to `sqrt(val)`. The first composite value occurs at `n = 40` (`40^2 + 40 + 41 = 1681 = 41^2`), illustrating why testing small cases cannot replace a proof.
