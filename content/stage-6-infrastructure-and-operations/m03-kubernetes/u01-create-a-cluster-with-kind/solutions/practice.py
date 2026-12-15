def resolve_context(kubeconfig, context_name=None):
    name = context_name if context_name is not None else kubeconfig["current-context"]
    ctx = kubeconfig["contexts"][name]
    cluster_name = ctx["cluster"]
    cluster = kubeconfig["clusters"][cluster_name]
    return {
        "context": name,
        "cluster": cluster_name,
        "server": cluster["server"],
        "user": ctx["user"],
        "namespace": ctx.get("namespace") or "default",
    }


def summarize_nodes(nodes):
    return {
        "total": len(nodes),
        "ready": sum(1 for n in nodes if n["ready"]),
        "control_plane": sum(1 for n in nodes if n["role"] == "control-plane"),
        "worker": sum(1 for n in nodes if n["role"] == "worker"),
    }


def reconcile_count(desired, actual):
    if desired < 0 or actual < 0:
        raise ValueError("Replica counts must be non-negative")
    if desired > actual:
        return ("scale_up", desired - actual)
    if desired < actual:
        return ("scale_down", actual - desired)
    return ("noop", 0)
