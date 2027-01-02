def topo_apply_order(resources):
    """Return a deterministic lexicographical Kahn topological order."""
    import heapq

    for res_id, deps in resources.items():
        for dep in deps:
            if dep not in resources:
                raise ValueError(f"Missing dependency '{dep}' for resource '{res_id}'")

    in_degree = {}
    dependents = {res_id: [] for res_id in resources}
    for res_id, deps in resources.items():
        unique_deps = set(deps)
        in_degree[res_id] = len(unique_deps)
        for dep in unique_deps:
            dependents[dep].append(res_id)

    heap = [res_id for res_id, deg in in_degree.items() if deg == 0]
    heapq.heapify(heap)
    order = []
    while heap:
        node = heapq.heappop(heap)
        order.append(node)
        for nxt in dependents[node]:
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                heapq.heappush(heap, nxt)

    if len(order) != len(resources):
        raise ValueError("Dependency cycle detected")
    return order


def detect_iac_drift(state, live, desired):
    """Classify every key across state, live, and desired maps."""
    missing = object()
    in_sync = []
    external_drift = []
    pending_apply = []
    all_keys = sorted(set(state) | set(live) | set(desired))
    for key in all_keys:
        s = state.get(key, missing)
        l = live.get(key, missing)
        d = desired.get(key, missing)
        if l != s:
            external_drift.append(key)
        elif d != s:
            pending_apply.append(key)
        else:
            in_sync.append(key)
    return {
        "in_sync": in_sync,
        "external_drift": external_drift,
        "pending_apply": pending_apply,
    }


def evaluate_plan_guards(plan_actions, protected_types):
    """Block destructive delete or replace actions targeting protected resource types."""
    protected = set(protected_types)
    blocked = [
        item["address"]
        for item in plan_actions
        if item["action"] in ("delete", "replace") and item["type"] in protected
    ]
    return {"allowed": len(blocked) == 0, "blocked": blocked}
