def plan_changes(current, desired):
    plan = {}
    for rid in set(current) | set(desired):
        if rid not in current:
            plan[rid] = "create"
        elif rid not in desired:
            plan[rid] = "delete"
        elif current[rid] != desired[rid]:
            plan[rid] = "update"
        else:
            plan[rid] = "noop"
    return plan


def detect_drift(state, live):
    return sorted(rid for rid in set(state) | set(live) if state.get(rid) != live.get(rid))


def apply_plan(current, desired):
    import copy

    counts = {"create": 0, "update": 0, "delete": 0, "noop": 0}
    for rid in set(current) | set(desired):
        if rid not in current:
            counts["create"] += 1
        elif rid not in desired:
            counts["delete"] += 1
        elif current[rid] != desired[rid]:
            counts["update"] += 1
        else:
            counts["noop"] += 1
    return copy.deepcopy(desired), counts
