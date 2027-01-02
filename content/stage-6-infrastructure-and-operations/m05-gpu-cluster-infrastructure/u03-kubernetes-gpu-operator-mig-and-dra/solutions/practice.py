def diagnose_gpu_pod_pending(nodes, pod):
    """Diagnose why a GPU pod stays Pending or whether it can be scheduled."""
    def _tolerates(taint, tolerations):
        taint_key = taint.get("key", "")
        taint_value = taint.get("value", "")
        taint_effect = taint.get("effect", "")
        for tol in tolerations:
            tol_effect = tol.get("effect", "")
            if tol_effect and tol_effect != taint_effect:
                continue
            operator = tol.get("operator", "Equal")
            tol_key = tol.get("key", "")
            if operator == "Exists":
                if tol_key == "" or tol_key == taint_key:
                    return True
            elif operator == "Equal":
                if tol_key == taint_key and tol.get("value", "") == taint_value:
                    return True
        return False

    ready_nodes = [node for node in nodes if node.get("ready")]
    if not ready_nodes:
        return "NoReadyNodes"

    node_selector = pod.get("node_selector", {})
    label_matched = [
        node for node in ready_nodes
        if all(node.get("labels", {}).get(k) == v for k, v in node_selector.items())
    ]
    if not label_matched:
        return "LabelMismatch"

    tolerations = pod.get("tolerations", [])
    taint_matched = [
        node for node in label_matched
        if all(
            _tolerates(taint, tolerations)
            for taint in node.get("taints", [])
            if taint.get("effect") == "NoSchedule"
        )
    ]
    if not taint_matched:
        return "TaintMismatch"

    gpu_request = pod.get("gpu_request", 0)
    capable = [
        node for node in taint_matched
        if node.get("allocatable_gpus", 0) - node.get("allocated_gpus", 0) >= gpu_request
    ]
    if not capable:
        return "InsufficientGPU"

    return "Scheduled"


def pack_mig_profiles(total_slices, requests):
    """Sequentially pack MIG workload requests into total_slices."""
    if isinstance(total_slices, bool) or not isinstance(total_slices, int) or total_slices < 0:
        raise ValueError("total_slices must be a non-negative integer")

    valid_sizes = {1, 2, 3, 4, 7}
    for _, slices_needed in requests:
        if isinstance(slices_needed, bool) or not isinstance(slices_needed, int) or slices_needed not in valid_sizes:
            raise ValueError(f"Invalid MIG slice size: {slices_needed}")

    remaining = total_slices
    allocated = []
    rejected = []
    for workload_id, slices_needed in requests:
        if remaining >= slices_needed:
            allocated.append(workload_id)
            remaining -= slices_needed
        else:
            rejected.append(workload_id)

    return {
        "allocated": allocated,
        "rejected": rejected,
        "remaining_slices": remaining,
    }


def recommend_gpu_sharing(workload):
    """Recommend a Kubernetes GPU sharing mode for a workload."""
    vram_fraction = workload["vram_fraction"]
    if (
        isinstance(vram_fraction, bool)
        or not isinstance(vram_fraction, (int, float))
        or not (0 < vram_fraction <= 1.0)
    ):
        raise ValueError("vram_fraction must be in (0, 1.0]")

    if workload["multi_node_training"] or vram_fraction > 0.5:
        return "exclusive"
    if workload["multi_tenant_isolation"]:
        return "mig"
    return "time-slicing"
