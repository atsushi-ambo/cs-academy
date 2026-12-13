def recommend_adaptation(needs_live_data, custom_style, labeled_examples, strict_citations):
    if labeled_examples < 0:
        raise ValueError("invalid labeled_examples")
    needs_rag = bool(needs_live_data or strict_citations)
    use_lora = bool(custom_style and labeled_examples >= 200)
    if needs_rag and use_lora:
        return "hybrid"
    if needs_rag:
        return "rag"
    if use_lora:
        return "lora"
    return "prompting"


def estimate_lora_footprint(hidden_dim, num_layers, rank, matrices_per_layer=4, bytes_per_param=2):
    if (
        hidden_dim <= 0
        or num_layers <= 0
        or rank <= 0
        or matrices_per_layer <= 0
        or bytes_per_param <= 0
        or rank > hidden_dim
    ):
        raise ValueError("invalid lora configuration")
    total_matrices = num_layers * matrices_per_layer
    full_matrix_params = total_matrices * hidden_dim * hidden_dim
    adapter_params = total_matrices * rank * (hidden_dim + hidden_dim)
    return {
        "full_matrix_params": full_matrix_params,
        "adapter_params": adapter_params,
        "reduction_ratio": adapter_params / full_matrix_params,
        "adapter_mb": (adapter_params * bytes_per_param) / 1_000_000,
    }


def estimate_training_vram_gb(
    base_params_b,
    adapter_params_m,
    base_bits=4,
    optimizer_bytes_per_trainable=8,
    activation_gb=2.0,
):
    if (
        base_params_b <= 0
        or adapter_params_m < 0
        or base_bits not in (4, 8, 16, 32)
        or optimizer_bytes_per_trainable < 0
        or activation_gb < 0
    ):
        raise ValueError("invalid vram parameters")
    weights_gb = base_params_b * (base_bits / 8.0)
    adapter_gb = (adapter_params_m * 2.0) / 1000.0
    optimizer_gb = (adapter_params_m * optimizer_bytes_per_trainable) / 1000.0
    return {
        "weights_gb": weights_gb,
        "adapter_gb": adapter_gb,
        "optimizer_gb": optimizer_gb,
        "total_gb": weights_gb + adapter_gb + optimizer_gb + activation_gb,
    }
