# Solutions for IaC State Graphs, Drift Detection, and Policy Guards

## `topo_apply_order`

First check that every dependency listed in `resources.values()` is itself a key in `resources`, raising `ValueError` immediately if any dependency is missing. Deduplicate each resource's dependencies with `set(deps)` so duplicate entries do not inflate `in_degree`, then build the reverse `dependents` adjacency lists. Seed a min-heap (`heapq`) with all nodes whose `in_degree` is `0`. Repeatedly pop the lexicographically smallest node, append it to `order`, decrement each dependent's `in_degree`, and push any newly zeroed dependent onto the heap. Finally, verify `len(order) == len(resources)`; otherwise at least one cycle blocked progress and `ValueError` is raised.

## `detect_iac_drift`

Create a private sentinel `missing = object()` inside the function so an explicit `None` value is never confused with an absent key. Iterate across the sorted union of keys from `state`, `live`, and `desired`. Check `l != s` first so out-of-band modifications, deletions, or unmanaged live resources are classified as `external_drift`. Next check `d != s` for `pending_apply` changes waiting to be reconciled from Git. Everything else matches across all three views and belongs in `in_sync`.

## `evaluate_plan_guards`

Convert `protected_types` to a `set` for O(1) lookup. Scan `plan_actions` in order and collect `address` whenever `action` is `"delete"` or `"replace"` and `type` is protected. Return `{"allowed": len(blocked) == 0, "blocked": blocked}` so callers receive both a boolean gate result and the ordered list of offending resource addresses.
