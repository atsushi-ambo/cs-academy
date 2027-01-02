def kv_cache_blocks_needed(seq_len, block_size):
    """Compute PagedAttention KV cache block count and last-block wasted slots.

    Rules:
        - seq_len == 0 -> {"blocks": 0, "wasted_slots": 0}
        - blocks = ceil(seq_len / block_size)
        - wasted_slots = blocks * block_size - seq_len

    Validation:
        - seq_len must be an int >= 0 (not bool)
        - block_size must be an int > 0 (not bool)
    Raise ValueError on invalid inputs.

    Examples:
        kv_cache_blocks_needed(0, 16) -> {"blocks": 0, "wasted_slots": 0}
        kv_cache_blocks_needed(32, 16) -> {"blocks": 2, "wasted_slots": 0}
        kv_cache_blocks_needed(33, 16) -> {"blocks": 3, "wasted_slots": 15}
    """
    raise NotImplementedError("Implement kv_cache_blocks_needed")


def simulate_continuous_batching(requests, max_batch_size):
    """Simulate iteration-level continuous batching starting at tick 0.

    Each request is a dict {"id": str, "decode_steps": int}. All requests are
    ready at tick 0. Active slots are filled up to max_batch_size in request
    order. Each tick decrements every active request's remaining steps by 1,
    records completion_tick[id] = tick for any reaching 0, removes completed
    requests, and backfills freed slots on the next tick.

    Validation:
        - max_batch_size must be an int > 0 (not bool)
        - every request's decode_steps must be an int > 0 (not bool)
    Raise ValueError on invalid inputs.

    Return:
        {"total_ticks": int, "completion_tick": {id: tick}}
    """
    raise NotImplementedError("Implement simulate_continuous_batching")


def estimate_serving_slo(ttft_ms_list, tpot_ms_list, ttft_slo_ms, tpot_slo_ms):
    """Evaluate serving SLO compliance using nearest-rank p95 TTFT and TPOT.

    Nearest-rank p95 for sorted list of length n:
        sorted_vals[math.ceil(0.95 * n) - 1]

    Validation:
        - raise ValueError if ttft_ms_list or tpot_ms_list is empty

    Return:
        {
            "p95_ttft_ms": float,
            "p95_tpot_ms": float,
            "meets_slo": p95_ttft_ms <= ttft_slo_ms and p95_tpot_ms <= tpot_slo_ms,
        }
    """
    raise NotImplementedError("Implement estimate_serving_slo")
