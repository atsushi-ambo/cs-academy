def topo_apply_order(resources):
    """Return a deterministic lexicographical Kahn topological order.

    resources maps res_id -> list of dependency res_ids that must exist before res_id.
    Use heapq so the lexicographically smallest ready resource is always chosen next.
    Raise ValueError if any dependency is missing or if the graph contains a cycle.

    Examples:
        topo_apply_order({"app": ["vpc"], "vpc": []}) -> ["vpc", "app"]
        topo_apply_order({}) -> []
    """
    raise NotImplementedError("Implement topo_apply_order")


def detect_iac_drift(state, live, desired):
    """Classify every key across state, live, and desired maps.

    Returns a dict with sorted lists for:
        - "external_drift": live differs from state (including missing vs None)
        - "pending_apply": live matches state, desired differs from state
        - "in_sync": state, live, and desired all match

    Use a unique object() sentinel inside the function so None is distinct from missing.
    """
    raise NotImplementedError("Implement detect_iac_drift")


def evaluate_plan_guards(plan_actions, protected_types):
    """Block destructive delete or replace actions targeting protected resource types.

    plan_actions is a list of {"address": str, "type": str, "action": str}.
    Return {"allowed": bool, "blocked": [addresses...]} preserving input order.
    """
    raise NotImplementedError("Implement evaluate_plan_guards")
