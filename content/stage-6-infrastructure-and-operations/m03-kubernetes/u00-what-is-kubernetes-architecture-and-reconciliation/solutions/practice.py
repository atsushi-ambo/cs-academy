def reconcile_replicas(desired, pods):
    """Compute replica creation or deletion actions to reach desired active Pods."""
    if desired < 0:
        raise ValueError("desired must be non-negative")
    active = [pod for pod in pods if pod["status"] in ("Running", "Pending")]
    diff = desired - len(active)
    if diff > 0:
        return {"create": diff, "delete": []}
    if diff == 0:
        return {"create": 0, "delete": []}
    excess = -diff
    by_name_desc = sorted(active, key=lambda pod: pod["name"], reverse=True)
    prioritized = sorted(
        by_name_desc,
        key=lambda pod: 0 if pod["status"] == "Pending" else 1,
    )
    return {"create": 0, "delete": [pod["name"] for pod in prioritized[:excess]]}


def schedule_pod(nodes, pod_req):
    """Select the best ready node for a Pod request, or return None."""
    req_cpu = pod_req["cpu"]
    req_mem = pod_req["mem_gb"]
    candidates = [
        node
        for node in nodes
        if node["ready"]
        and node["free_cpu"] >= req_cpu
        and node["free_mem_gb"] >= req_mem
    ]
    if not candidates:
        return None
    best = min(
        candidates,
        key=lambda node: (
            -(node["free_cpu"] - req_cpu),
            -(node["free_mem_gb"] - req_mem),
            node["name"],
        ),
    )
    return best["name"]


def diagnose_pod_state(status):
    """Classify a Pod into a deterministic diagnostic state."""
    if not status.get("scheduled"):
        return "Pending"
    waiting_reason = status.get("waiting_reason")
    if waiting_reason in ("ImagePullBackOff", "ErrImagePull"):
        return "ImagePullBackOff"
    exit_code = status.get("exit_code")
    if status.get("oom_killed") or exit_code == 137:
        return "OOMKilled"
    if waiting_reason == "CrashLoopBackOff" or (
        exit_code is not None and exit_code != 0
    ):
        return "CrashLoopBackOff"
    if status.get("ready"):
        return "Healthy"
    return "Pending"
