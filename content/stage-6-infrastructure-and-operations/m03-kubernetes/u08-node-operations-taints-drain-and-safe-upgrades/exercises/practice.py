def can_schedule_with_taints(node_taints, pod_tolerations):
    """Return True iff every NoSchedule/NoExecute taint is matched by a toleration.

    Each taint dict has keys: "key", "value", "effect".
    Only taints with effect in ("NoSchedule", "NoExecute") block scheduling;
    "PreferNoSchedule" is ignored by this hard check.

    Each toleration dict has keys: "key", "operator", "value", "effect".
    Matching rules:
        - Effect matches when tol["effect"] == "" or tol["effect"] == taint["effect"].
        - When operator == "Exists": value is ignored; empty key matches all keys,
          otherwise tol["key"] must equal taint["key"].
        - When operator == "Equal" (default): both key and value must match exactly.
    """
    raise NotImplementedError("Implement can_schedule_with_taints")


def can_evict_under_pdb(ready_pods, min_available, evicting_count):
    """Return True iff evicting Pods keeps ready replicas >= min_available.

    Raise ValueError if any input is negative.
    """
    raise NotImplementedError("Implement can_evict_under_pdb")


def plan_rolling_node_upgrade(nodes, gate_results):
    """Plan a one-by-one rolling node upgrade halting on the first failed gate.

    nodes is an ordered list of node names.
    gate_results maps node name -> bool (True = passed gate, False = failed).
    Missing entries are treated as False.

    Return:
        {
            "upgraded": [...],
            "failed_node": str | None,
            "untouched": [...],
        }
    """
    raise NotImplementedError("Implement plan_rolling_node_upgrade")
