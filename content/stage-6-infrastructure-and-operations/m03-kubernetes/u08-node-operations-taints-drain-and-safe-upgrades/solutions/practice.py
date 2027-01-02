def can_schedule_with_taints(node_taints, pod_tolerations):
    """Return True iff every NoSchedule/NoExecute taint is matched by a toleration."""
    for taint in node_taints:
        effect = taint["effect"]
        if effect not in ("NoSchedule", "NoExecute"):
            continue
        taint_key = taint["key"]
        taint_value = taint.get("value", "")
        matched = False
        for tol in pod_tolerations:
            tol_effect = tol.get("effect", "")
            if tol_effect != "" and tol_effect != effect:
                continue
            tol_key = tol.get("key", "")
            tol_operator = tol.get("operator", "Equal")
            if tol_operator == "Exists":
                if tol_key == "" or tol_key == taint_key:
                    matched = True
                    break
            elif tol_operator == "Equal":
                if tol_key == taint_key and tol.get("value", "") == taint_value:
                    matched = True
                    break
        if not matched:
            return False
    return True


def can_evict_under_pdb(ready_pods, min_available, evicting_count):
    """Return True iff evicting Pods keeps ready replicas >= min_available."""
    if ready_pods < 0 or min_available < 0 or evicting_count < 0:
        raise ValueError("ready_pods, min_available, and evicting_count must be non-negative")
    return ready_pods - evicting_count >= min_available


def plan_rolling_node_upgrade(nodes, gate_results):
    """Plan a one-by-one rolling node upgrade halting on the first failed gate."""
    upgraded = []
    failed_node = None
    untouched = []
    for idx, node in enumerate(nodes):
        if gate_results.get(node, False):
            upgraded.append(node)
        else:
            failed_node = node
            untouched = list(nodes[idx + 1:])
            break
    return {
        "upgraded": upgraded,
        "failed_node": failed_node,
        "untouched": untouched,
    }
