def kv_cache_bytes(batch_size, seq_len, num_layers, num_kv_heads, head_dim, bytes_per_elem=2):
    raise NotImplementedError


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
    raise NotImplementedError


def simulate_continuous_batching(decode_lengths, max_batch_size):
    raise NotImplementedError
