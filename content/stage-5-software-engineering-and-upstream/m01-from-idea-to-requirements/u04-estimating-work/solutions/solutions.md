# Solutions

## `project_pert`

Sum each task's expected duration `(o + 4 * m + p) / 6` and sum each task's variance `((p - o) / 6) ** 2`. Take the square root of the total variance for the combined standard deviation, and round both numbers to 2 decimal places.

## `plan_sprint`

Track remaining capacity starting at `capacity`. Iterate through `backlog` in priority order, selecting any item whose points fit in `remaining` and decrementing `remaining`.

## `needs_breakdown`

Compute `(p - o) / 6` for each `(name, o, m, p)` tuple and collect the names where the standard deviation strictly exceeds `max_sd`.
