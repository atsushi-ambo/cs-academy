def check_cuda_compatibility(driver_max_cuda, container_cuda, forward_compat=False):
    """Check whether a host NVIDIA driver can run a container CUDA version.

    Versions are (major, minor) integer tuples.
    - Without forward_compat: valid iff driver_max_cuda >= container_cuda.
    - With forward_compat=True: valid if driver_max_cuda >= container_cuda
      OR both share the same major version (driver_max_cuda[0] == container_cuda[0]).

    Return a bool.
    """
    raise NotImplementedError("Implement check_cuda_compatibility")


def triage_missing_gpu(checks):
    """Return the first failing layer name from bottom to top, or 'healthy'.

    Ordered layers:
        1. ("pcie_visible", "hardware_or_bios")
        2. ("kernel_module_loaded", "kernel_driver_mismatch")
        3. ("secure_boot_ok", "module_signing")
        4. ("nvidia_smi_ok", "driver_runtime")
        5. ("container_toolkit_ok", "container_runtime")
        6. ("cuda_smoke_ok", "cuda_compatibility")

    Missing keys are treated as False.
    """
    raise NotImplementedError("Implement triage_missing_gpu")


def match_gpu_nic_numa(gpus, nics):
    """Pair each GPU (in input order) with an unused NIC on the same NUMA node.

    Args:
        gpus: list of {"id": str, "numa": int}
        nics: list of {"name": str, "numa": int}

    Pick the lowest NIC name (lexicographically) among unused NICs on the same NUMA node.
    If no same-NUMA NIC remains, record None.

    Return {gpu_id: nic_name | None}.
    """
    raise NotImplementedError("Implement match_gpu_nic_numa")
