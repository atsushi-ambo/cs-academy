def recommend_adaptation(needs_live_data, custom_style, labeled_examples, strict_citations):
    raise NotImplementedError


def estimate_lora_footprint(hidden_dim, num_layers, rank, matrices_per_layer=4, bytes_per_param=2):
    raise NotImplementedError


def estimate_training_vram_gb(
    base_params_b,
    adapter_params_m,
    base_bits=4,
    optimizer_bytes_per_trainable=8,
    activation_gb=2.0,
):
    raise NotImplementedError
