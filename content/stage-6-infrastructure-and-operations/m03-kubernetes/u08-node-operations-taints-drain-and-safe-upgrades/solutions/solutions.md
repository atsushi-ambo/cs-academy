# Solutions for Kubernetes Node Operations: Taints, Tolerations, Drain, and Safe Rolling Upgrades

## `can_schedule_with_taints`

Iterate through `node_taints` and skip any taint whose `effect` is not `"NoSchedule"` or `"NoExecute"` (so `"PreferNoSchedule"` remains a soft hint). For each blocking taint, search `pod_tolerations` for at least one match: the toleration `effect` must be empty or equal to the taint's `effect`; if `operator == "Exists"`, ignore `value` and accept either an empty `key` (wildcard) or an exact `key` match; if `operator == "Equal"`, require both `key` and `value` to match. If any blocking taint goes unmatched, return `False`; otherwise return `True`.

## `can_evict_under_pdb`

Validate that `ready_pods`, `min_available`, and `evicting_count` are all non-negative (raising `ValueError` otherwise). Then check `ready_pods - evicting_count >= min_available`, allowing exact equality so drain can evict down to the exact configured minimum budget.

## `plan_rolling_node_upgrade`

Walk through `nodes` in order with `enumerate`. If `gate_results.get(node, False)` is `True`, append the node to `upgraded` (simulating a completed `cordon -> drain -> upgrade -> gate -> uncordon` cycle). On the very first failure (or missing gate entry), record `failed_node = node`, slice the remaining nodes into `untouched = list(nodes[idx + 1:])`, and `break` immediately so the failed node stays cordoned and later nodes are never touched.
