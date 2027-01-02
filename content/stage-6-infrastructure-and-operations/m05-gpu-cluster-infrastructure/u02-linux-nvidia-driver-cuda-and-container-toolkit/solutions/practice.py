def check_cuda_compatibility(driver_max_cuda, container_cuda, forward_compat=False):
    """Check whether a host NVIDIA driver can run a container CUDA version."""
    if driver_max_cuda >= container_cuda:
        return True
    if forward_compat and driver_max_cuda[0] == container_cuda[0]:
        return True
    return False


def triage_missing_gpu(checks):
    """Return the first failing layer name from bottom to top, or 'healthy'."""
    layers = [
        ("pcie_visible", "hardware_or_bios"),
        ("kernel_module_loaded", "kernel_driver_mismatch"),
        ("secure_boot_ok", "module_signing"),
        ("nvidia_smi_ok", "driver_runtime"),
        ("container_toolkit_ok", "container_runtime"),
        ("cuda_smoke_ok", "cuda_compatibility"),
    ]
    for key, layer_name in layers:
        if not checks.get(key, False):
            return layer_name
    return "healthy"


def match_gpu_nic_numa(gpus, nics):
    """Pair each GPU (in input order) with an unused NIC on the same NUMA node."""
    by_numa = {}
    for nic in nics:
        by_numa.setdefault(nic["numa"], []).append(nic["name"])
    for numa in by_numa:
        by_numa[numa].sort()
    result = {}
    for gpu in gpus:
        candidates = by_numa.get(gpu["numa"])
        if candidates:
            result[gpu["id"]] = candidates.pop(0)
        else:
            result[gpu["id"]] = None
    return result
