# Answers for Fixing a merge conflict

## `merge_value`

Comparing up to three pairs of values costs O(n) time for up to n characters and O(1) extra space. The status tells deletion and conflict apart.

Next practice

- Trace an add-add or a delete-delete case

## `conflicting_paths`

Each path needs up to three lookups and three text comparisons. For p bounded-length names and t total text characters, time is O(p + t) and extra space is O(p).

Next practice

- List files that can merge without a manual choice

## `apply_resolutions`

A missing choice produces no final snapshot. On success the returned map holds every chosen result. Time and extra space are O(f + k) for f clean entries and k conflicts.

Next practice

- Resolve an edit and a deletion in the same merge
