def reconcile_replicas(desired, pods):
    """Compute replica creation or deletion actions to reach desired active Pods.

    Active Pods are those whose status is "Running" or "Pending".
    "Failed" and "Terminating" Pods are ignored.

    Rules:
        - Raise ValueError if desired < 0.
        - If active < desired, return {"create": desired - active, "delete": []}.
        - If active == desired, return {"create": 0, "delete": []}.
        - If active > desired, delete (active - desired) active Pods,
          preferring "Pending" before "Running", and within the same status
          preferring the lexicographically largest name. Return
          {"create": 0, "delete": [...]}.
    """
    raise NotImplementedError("Implement reconcile_replicas")


def schedule_pod(nodes, pod_req):
    """Select the best ready node for a Pod request, or return None.

    Each node dict has keys: "name", "ready", "free_cpu", "free_mem_gb".
    pod_req has keys: "cpu", "mem_gb".

    Rules:
        - Keep only nodes with ready is True, free_cpu >= cpu, and
          free_mem_gb >= mem_gb.
        - Among eligible nodes, choose the one with the largest
          (free_cpu - cpu, free_mem_gb - mem_gb).
        - Break ties by the lexicographically smallest node name.
        - Return None if no node is eligible.
    """
    raise NotImplementedError("Implement schedule_pod")


def diagnose_pod_state(status):
    """Classify a Pod into a deterministic diagnostic state.

    status has keys: "scheduled" (bool), "waiting_reason" (str | None),
    "oom_killed" (bool), "exit_code" (int | None), "ready" (bool).

    Precedence:
        1. not scheduled -> "Pending"
        2. waiting_reason in ("ImagePullBackOff", "ErrImagePull") -> "ImagePullBackOff"
        3. oom_killed is True or exit_code == 137 -> "OOMKilled"
        4. waiting_reason == "CrashLoopBackOff" or (exit_code is not None and exit_code != 0)
           -> "CrashLoopBackOff"
        5. ready is True -> "Healthy"
        6. Otherwise -> "Pending"
    """
    raise NotImplementedError("Implement diagnose_pod_state")
