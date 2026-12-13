# Practice solutions

## `count_combinations`

Using symmetry `C(n, k) == C(n, n - k)` shrinks the loop to `min(k, n - k)` steps. Each step multiplies by `(n - k + i)` and divides cleanly by `i` using integer division `//`, giving exact integers in O(min(k, n - k)) time and O(1) space.

## `prob_at_least_one`

The complement of "at least one success" is "zero successes". Since trials are independent, the probability of zero successes is `(1 - p) ** trials`, so the answer is `1 - (1 - p) ** trials` in O(log trials) time.

## `expected_value`

Sum `value * prob` across all `(value, prob)` pairs. This runs in O(n) time and O(1) extra space.
