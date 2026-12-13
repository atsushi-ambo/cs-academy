def kv_cache_bytes(batch_size, seq_len, num_layers, num_kv_heads, head_dim, bytes_per_elem=2):
    values = (batch_size, seq_len, num_layers, num_kv_heads, head_dim, bytes_per_elem)
    if any(type(v) is not int or v <= 0 for v in values):
        raise ValueError("invalid kv cache configuration")
    return 2 * batch_size * seq_len * num_layers * num_kv_heads * head_dim * bytes_per_elem


def max_concurrent_sequences(
    vram_gb,
    params_billions,
    weight_bits,
    seq_len,
    num_layers,
    num_kv_heads,
    head_dim,
    kv_bytes_per_elem=2,
    reserve_gb=2.0,
):
    if (
        vram_gb <= 0
        or params_billions <= 0
        or weight_bits not in (4, 8, 16)
        or seq_len <= 0
        or num_layers <= 0
        or num_kv_heads <= 0
        or head_dim <= 0
        or kv_bytes_per_elem <= 0
        or reserve_gb < 0
    ):
        raise ValueError("invalid serving budget")
    weights_gb = params_billions * (weight_bits / 8.0)
    available_kv_bytes = (vram_gb - weights_gb - reserve_gb) * 1_000_000_000
    if available_kv_bytes <= 0:
        return 0
    per_seq_bytes = 2 * seq_len * num_layers * num_kv_heads * head_dim * kv_bytes_per_elem
    return int(available_kv_bytes // per_seq_bytes)


def simulate_continuous_batching(decode_lengths, max_batch_size):
    if max_batch_size <= 0 or any(length <= 0 for length in decode_lengths):
        raise ValueError("invalid batching inputs")
    if not decode_lengths:
        return {"total_steps": 0, "utilization": 0.0, "completion_steps": []}
    queue = [[idx, length] for idx, length in enumerate(decode_lengths)]
    active = []
    completion_steps = [0] * len(decode_lengths)
    step = 0
    while queue or active:
        while queue and len(active) < max_batch_size:
            active.append(queue.pop(0))
        step += 1
        next_active = []
        for slot in active:
            slot[1] -= 1
            if slot[1] == 0:
                completion_steps[slot[0]] = step
            else:
                next_active.append(slot)
        active = next_active
    utilization = sum(decode_lengths) / (step * max_batch_size)
    return {
        "total_steps": step,
        "utilization": utilization,
        "completion_steps": completion_steps,
    }
