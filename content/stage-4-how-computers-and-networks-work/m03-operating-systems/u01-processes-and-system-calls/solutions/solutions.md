# Practice solutions

## `request`

The kernel model selects a call and does at most one dictionary lookup after a key check. For fixed-size keys, it takes O(1) average time and O(1) extra space.

## `timeline`

Scan the events in order so each event sees the current state. Time is O(n), extra working space is O(1), and the output needs O(n) space.

## `run_turns`

The list solution uses one pop(0) per turn. For t turns and at most p processes, time is O(p + t × p). The queue needs O(p) working space and the output needs O(t) space.

## Next practice

- Two ready queues
- A wait and wake timeline
