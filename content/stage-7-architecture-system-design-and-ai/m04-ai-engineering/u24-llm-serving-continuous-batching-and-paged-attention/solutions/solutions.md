# Solutions for LLM Inference Serving Systems

## `kv_cache_blocks_needed`

Validate that `seq_len` is an `int >= 0` and `block_size` is an `int > 0` (excluding `bool`). Handle `seq_len == 0` by returning `0` blocks and `0` wasted slots. Otherwise compute integer ceiling division `(seq_len + block_size - 1) // block_size` to avoid floating-point rounding drift on large inputs, and compute `wasted_slots = blocks * block_size - seq_len`.

## `simulate_continuous_batching`

Validate `max_batch_size > 0` and every request's `decode_steps > 0` (excluding `bool`), and copy `(id, decode_steps)` pairs so the caller's input list is never mutated. On an empty request list, immediately return `{"total_ticks": 0, "completion_tick": {}}`. Each loop iteration refills `active` up to `max_batch_size` in arrival order, advances `tick` by 1, decrements every active request's remaining steps, records any that reach `0` into `completion_tick`, and drops them so freed slots backfill at the start of the next tick.

## `estimate_serving_slo`

Import `math` inside the function and raise `ValueError` if either latency list is empty. Sort both lists without mutating them and pick the nearest-rank p95 element at index `math.ceil(0.95 * n) - 1`. Convert both metrics to `float` and return `meets_slo` as `True` only when both `p95_ttft_ms <= ttft_slo_ms` and `p95_tpot_ms <= tpot_slo_ms`.
