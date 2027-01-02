def diagnose_gpu_pod_pending(nodes, pod):
    """Diagnose why a GPU pod stays Pending or whether it can be scheduled.

    Parameters:
        nodes: list of dicts with keys:
            name, ready, allocatable_gpus, allocated_gpus, labels, taints
        pod: dict with keys:
            gpu_request, node_selector, tolerations

    Check in this exact cascade order:
        1. No ready nodes -> "NoReadyNodes"
        2. Ready nodes matching all pod["node_selector"] labels -> "LabelMismatch"
        3. Matching nodes where all NoSchedule taints are tolerated -> "TaintMismatch"
        4. Tolerated nodes with allocatable_gpus - allocated_gpus >= gpu_request
           -> "InsufficientGPU"
        5. Otherwise -> "Scheduled"

    Toleration dicts contain key, operator ("Equal" or "Exists"), value, effect.
    An empty effect matches all taint effects. With operator "Exists", value is
    ignored and an empty key matches all taint keys.
    """
    raise NotImplementedError("Implement diagnose_gpu_pod_pending")


def pack_mig_profiles(total_slices, requests):
    """Sequentially pack MIG workload requests into total_slices.

    Valid slice sizes are positive integers in {1, 2, 3, 4, 7}.
    Raise ValueError if total_slices < 0 (or not an int / is a bool) or if any
    request asks for an invalid slice size.

    For each (workload_id, slices_needed):
        - If remaining slices >= slices_needed, allocate it and subtract slices.
        - Otherwise, record workload_id in rejected and keep checking later items.

    Return:
        {"allocated": [...], "rejected": [...], "remaining_slices": int}
    """
    raise NotImplementedError("Implement pack_mig_profiles")


def recommend_gpu_sharing(workload):
    """Recommend a Kubernetes GPU sharing mode for a workload.

    workload is a dict with keys:
        multi_node_training (bool)
        multi_tenant_isolation (bool)
        vram_fraction (float): must satisfy 0 < vram_fraction <= 1.0 else ValueError

    Rules:
        - multi_node_training or vram_fraction > 0.5 -> "exclusive"
        - else if multi_tenant_isolation -> "mig"
        - else -> "time-slicing"
    """
    raise NotImplementedError("Implement recommend_gpu_sharing")
