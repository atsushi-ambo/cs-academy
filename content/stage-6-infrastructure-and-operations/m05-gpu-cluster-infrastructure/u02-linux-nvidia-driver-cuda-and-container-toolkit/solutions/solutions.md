# Solutions for Linux GPU Node Setup: PCIe, NUMA, NVIDIA Driver, CUDA, and Container Toolkit

## `check_cuda_compatibility`

Compare `(major, minor)` integer tuples directly rather than strings (so `(12, 10) >= (12, 4)` evaluates to `True`). If `driver_max_cuda >= container_cuda`, return `True`. Otherwise, return `True` only when `forward_compat` is enabled and both tuples share the same major version (`driver_max_cuda[0] == container_cuda[0]`).

## `triage_missing_gpu`

Check the six layers in strict bottom-up order from `pcie_visible` through `cuda_smoke_ok`. Use `checks.get(key, False)` so omitted entries are treated safely as failures instead of raising `KeyError`. Return the first failing layer name, or `"healthy"` if all six checks pass.

## `match_gpu_nic_numa`

Group NIC names by their `numa` node and sort each group lexicographically so the lowest name is selected first. Iterate through `gpus` in input order, popping the first available NIC from that GPU's NUMA bucket (ensuring no NIC is reused) or recording `None` when none remain.
