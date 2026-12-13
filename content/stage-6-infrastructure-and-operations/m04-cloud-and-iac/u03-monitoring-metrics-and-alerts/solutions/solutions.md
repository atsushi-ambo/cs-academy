# Solutions

## `percentile`

Sort a copy of `values` and index at `math.ceil(p / 100 * len(ordered)) - 1`. Time is O(n log n) and extra space is O(n).

## `error_budget_remaining`

Compute `total_requests * (1 - slo_target) - bad_requests` and round to 6 decimal places to remove binary float representation noise. Time and space are O(1).

## `evaluate_alert`

Walk `samples` in reverse counting consecutive values `>= threshold`, stopping on the first value below `threshold`. Return `"firing"` at or above `required_consecutive`, `"pending"` when positive but below, and `"ok"` when zero. Time is O(n) worst-case and space is O(1).
