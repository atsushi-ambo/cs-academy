def kv_cache_blocks_needed(seq_len, block_size):
    """Compute PagedAttention KV cache block count and last-block wasted slots."""
    if isinstance(seq_len, bool) or not isinstance(seq_len, int) or seq_len < 0:
        raise ValueError("seq_len must be an int >= 0")
    if isinstance(block_size, bool) or not isinstance(block_size, int) or block_size <= 0:
        raise ValueError("block_size must be an int > 0")

    if seq_len == 0:
        return {"blocks": 0, "wasted_slots": 0}

    blocks = (seq_len + block_size - 1) // block_size
    return {"blocks": blocks, "wasted_slots": blocks * block_size - seq_len}


def simulate_continuous_batching(requests, max_batch_size):
    """Simulate iteration-level continuous batching starting at tick 0."""
    if (
        isinstance(max_batch_size, bool)
        or not isinstance(max_batch_size, int)
        or max_batch_size <= 0
    ):
        raise ValueError("max_batch_size must be an int > 0")

    pending = []
    for req in requests:
        steps = req["decode_steps"]
        if isinstance(steps, bool) or not isinstance(steps, int) or steps <= 0:
            raise ValueError("decode_steps must be an int > 0")
        pending.append([req["id"], steps])

    if not pending:
        return {"total_ticks": 0, "completion_tick": {}}

    active = []
    next_idx = 0
    completion_tick = {}
    tick = 0

    while active or next_idx < len(pending):
        while len(active) < max_batch_size and next_idx < len(pending):
            active.append(pending[next_idx])
            next_idx += 1

        tick += 1
        still_active = []
        for req_id, remaining in active:
            remaining -= 1
            if remaining == 0:
                completion_tick[req_id] = tick
            else:
                still_active.append([req_id, remaining])
        active = still_active

    return {"total_ticks": tick, "completion_tick": completion_tick}


def estimate_serving_slo(ttft_ms_list, tpot_ms_list, ttft_slo_ms, tpot_slo_ms):
    """Evaluate serving SLO compliance using nearest-rank p95 TTFT and TPOT."""
    import math

    if not ttft_ms_list or not tpot_ms_list:
        raise ValueError("ttft_ms_list and tpot_ms_list must not be empty")

    sorted_ttft = sorted(ttft_ms_list)
    sorted_tpot = sorted(tpot_ms_list)

    p95_ttft = float(sorted_ttft[math.ceil(0.95 * len(sorted_ttft)) - 1])
    p95_tpot = float(sorted_tpot[math.ceil(0.95 * len(sorted_tpot)) - 1])
    meets_slo = p95_ttft <= ttft_slo_ms and p95_tpot <= tpot_slo_ms

    return {
        "p95_ttft_ms": p95_ttft,
        "p95_tpot_ms": p95_tpot,
        "meets_slo": meets_slo,
    }
