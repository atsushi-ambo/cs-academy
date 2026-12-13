# Intervals and greedy choices

Interval problems appear constantly in scheduling, calendar systems, and
resource allocation. Almost all of them take `O(n log n)` time because sorting
imposes order.

## 1. Merging overlapping intervals (sort by start)

Sort by `start`. If `next_start <= current_end`, extend `current_end = max(current_end, next_end)`. Otherwise start a new block.

## 2. Activity selection (sort by end)

To pick the **maximum number of non-overlapping intervals**, sort by `end` and
always choose the earliest-finishing interval compatible with the previous one
(`start >= last_end`). By the **exchange argument**, finishing sooner can never
hurt future choices.

## 3. Peak concurrency (sweep line)

Sort `starts` and `ends` independently. Advance through `starts`, releasing any
meeting with `end <= start` before allocating a room. The maximum concurrent
count is the minimum number of rooms needed.

## 4. Knowing when greedy fails

Greedy is fast, but not always optimal (for instance, coin change with `[1, 3, 4]`
for target `6`). Always test greedy ideas against small counterexamples or
verify with an exchange argument.
