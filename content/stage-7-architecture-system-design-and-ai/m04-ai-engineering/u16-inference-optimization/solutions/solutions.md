# Solutions

## `kv_cache_bytes`

Each Transformer layer stores both Key and Value tensors (`2`), each with shape
`(batch_size, seq_len, num_kv_heads, head_dim)`. Validating strictly positive integer dimensions
and multiplying in O(1) time yields the exact byte footprint.

## `max_concurrent_sequences`

Subtracting static weight memory (`params_billions * weight_bits / 8`) and `reserve_gb` from total
`vram_gb` leaves the byte budget available for KV cache. Integer-dividing that budget by the
single-sequence KV cache size returns the safe concurrency limit, or `0` when weights exceed VRAM.

## `simulate_continuous_batching`

Maintaining a FIFO queue and an active slot list up to `max_batch_size` models iteration-level
scheduling: whenever a request finishes (`remaining == 0`), its slot opens on the very next decode
step. Total simulation time is O(sum(decode_lengths)).

## Next practice

- Add a `prefill_tokens` queue penalty so long prompts delay active decode steps (chunked prefill)
- Include group-wise quantization scale overhead inside `max_concurrent_sequences`
- Track per-request TTFT and TPOT distributions across simulated arrival timestamps
