# Practice solutions

## `merge_intervals`

Sort intervals by start time in O(n log n) time. Scan once: if `s <= merged[-1][1]`, extend the end with `max(merged[-1][1], e)`; otherwise start a new interval.

## `max_non_overlapping`

Sort intervals by end time in O(n log n) time and greedily select each interval with `s >= last_end`. Finishing earliest always leaves the most remaining timeline for subsequent intervals.

## `min_meeting_rooms`

Sort `starts` and `ends` separately in O(n log n) time. Sweep through `starts`, releasing every room with `end <= s` before allocating one for `s`, and track the peak active count.
