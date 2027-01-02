# Solutions for Distributed LLM Training: Parallelism and ZeRO Memory Math

## `zero_memory_per_gpu_gb`

First validate that `param_billions` is a positive finite number (excluding `bool`), `dp_size` is an `int >= 1` (excluding `bool`), and `zero_stage` is an `int` in `(0, 1, 2, 3)`. Because 1 billion parameters at 1 byte per parameter equals exactly 1 decimal GB (`10^9` bytes), multiply `param_billions` by the per-GPU effective bytes per parameter:

- Stage 0 (replicated): `16`
- Stage 1 (shard 12B optimizer states): `4 + 12 / dp_size`
- Stage 2 (shard 12B optimizer states + 2B gradients): `2 + 14 / dp_size`
- Stage 3 (shard weights + gradients + optimizer states): `16 / dp_size`

Round the resulting float to 2 decimal places.

## `pipeline_bubble_fraction`

Validate that both `num_stages` (`p`) and `microbatches` (`m`) are positive integers (rejecting booleans). Compute `(p - 1) / (m + p - 1)` and round to 4 decimal places. When `p == 1`, there is no pipeline handoff and the bubble fraction is `0.0`. Increasing `m` while holding `p` fixed shrinks the bubble toward `0`.

## `choose_parallelism_plan`

Validate that `total_gpus`, `tp_size`, and `pp_size` are positive integers (excluding booleans). Compute `model_replica_gpus = tp_size * pp_size`, verify `total_gpus % model_replica_gpus == 0`, and derive `dp = total_gpus // model_replica_gpus`. Returning all four keys lets callers inspect both per-replica footprint and cluster-wide data-parallel width.
