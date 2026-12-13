# Solutions

## `plan_changes`

Iterate over the union of resource IDs in `current` and `desired`, classifying each as `"create"`, `"delete"`, `"update"`, or `"noop"`. Time and space are O(n) for n resources.

## `detect_drift`

Compare `state.get(rid)` and `live.get(rid)` across `set(state) | set(live)` and return the sorted list of differing IDs. Time is O(n log n).

## `apply_plan`

Count each planned action across `set(current) | set(desired)` and return a deep copy of `desired` alongside the counts dictionary so inputs are never mutated and a second apply yields all `"noop"`. Time and space are O(n).
