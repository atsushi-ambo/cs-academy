# Solutions for GPU on Kubernetes: Device Plugin, NVIDIA GPU Operator, MIG, and DRA

## `diagnose_gpu_pod_pending`

Filter the cluster nodes in the exact scheduling cascade order: first keep only `ready` nodes (`NoReadyNodes`), then nodes matching every key/value in `node_selector` (`LabelMismatch`), then nodes whose `NoSchedule` taints are all tolerated (`TaintMismatch`), and finally nodes with `allocatable_gpus - allocated_gpus >= gpu_request` (`InsufficientGPU`). If at least one node passes all four checks, return `"Scheduled"`.

Inside the function, `_tolerates` handles Kubernetes toleration semantics: an empty `effect` matches any taint effect, `operator == "Exists"` ignores `value` (and an empty `key` matches any key), and `operator == "Equal"` requires both `key` and `value` to match.

## `pack_mig_profiles`

Validate `total_slices` (non-negative `int`, rejecting `bool`) and every `slices_needed` (must be an `int` in `{1, 2, 3, 4, 7}`) before modifying state so invalid requests always fail fast with `ValueError`. Then walk `requests` in order, allocating whenever `remaining >= slices_needed` and recording skipped items in `rejected` without stopping early so smaller later workloads can still fit.

## `recommend_gpu_sharing`

Validate `vram_fraction` as a real number strictly greater than `0` and at most `1.0` (raising `ValueError` otherwise, including for booleans). Check `multi_node_training or vram_fraction > 0.5` first to return `"exclusive"`, then check `multi_tenant_isolation` for `"mig"`, and fall back to `"time-slicing"`.
