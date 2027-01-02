# Solutions for OS Internals: CPU Scheduling and Page Replacement

## `round_robin_schedule`

Validate `quantum > 0` first so invalid inputs raise `ValueError` even when `jobs` is empty. Use a `collections.deque` as the ready queue storing `[name, remaining]` pairs. On each turn pop the left entry, advance `elapsed` by `min(remaining, quantum)`, and either append the job back to the right when `remaining > 0` or record `(name, elapsed)` when it finishes.

## `average_turnaround_sjf`

Return `0.0` immediately for an empty job list. Otherwise sort the burst times in ascending order, accumulate the running completion time `elapsed`, and sum every job's turnaround time (equal to `elapsed` because all jobs arrive at `t = 0`). Divide by the number of jobs and round to 2 decimal places.

## `count_page_faults`

Validate `capacity > 0` and verify `policy` is `"fifo"`, `"lru"`, or `"opt"`. For `"fifo"`, combine a `deque` (eviction order) with a `set` (O(1) membership) and leave order unchanged on hits. For `"lru"`, use an `OrderedDict` and call `move_to_end(page)` on every hit while evicting with `popitem(last=False)`. For `"opt"`, evict the resident page whose next appearance after the current index is farthest away (or `float("inf")` if never referenced again).
