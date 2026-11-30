# Practice solutions

## `locate`

Compute the line once and map it to one slot. Time and extra space are O(1) for fixed-width addresses.

## `trace`

Read each address once and update its slot. For n reads and s slots, time is O(n + s). The slots use O(s) space. Building the marks and result takes O(n) more space.

## `compare_traces`

Reset the slots for each trace. For t traces, s slots, and n total reads, time is O(t × s + n). Slots need O(s) working space and the answer uses O(t) space.

## Next practice

- Two-level cache trace
- Row and column access patterns
