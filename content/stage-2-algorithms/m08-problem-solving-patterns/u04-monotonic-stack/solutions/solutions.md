# Practice solutions

## `next_greater_elements`

Maintain a monotonic decreasing stack of indices. Whenever `x > nums[stack[-1]]`, `x` is the first greater value to the right of `stack[-1]`. Each index is pushed once and popped at most once: O(n) time, O(n) space.

## `daily_temperatures`

Same monotonic decreasing stack of day indices, storing the distance `i - prev` instead of the temperature value. O(n) time and O(n) space.

## `largest_rectangle_area`

Maintain a monotonic increasing stack of bar indices and append a trailing `0` sentinel so every bar is eventually popped. When bar `idx` is popped by a shorter bar at `i`, its maximal span runs from `(stack[-1] + 1 if stack else 0)` up to `i - 1`. O(n) time and O(n) space.
