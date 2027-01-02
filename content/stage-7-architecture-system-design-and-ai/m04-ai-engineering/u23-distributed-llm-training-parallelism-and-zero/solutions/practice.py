def zero_memory_per_gpu_gb(param_billions, dp_size, zero_stage):
    """Estimate per-GPU model state memory (decimal GB) for mixed-precision AdamW."""
    import math

    if (
        isinstance(param_billions, bool)
        or not isinstance(param_billions, (int, float))
        or not math.isfinite(param_billions)
        or param_billions <= 0
    ):
        raise ValueError("param_billions must be a positive finite number")
    if isinstance(dp_size, bool) or not isinstance(dp_size, int) or dp_size < 1:
        raise ValueError("dp_size must be an int >= 1")
    if (
        isinstance(zero_stage, bool)
        or not isinstance(zero_stage, int)
        or zero_stage not in (0, 1, 2, 3)
    ):
        raise ValueError("zero_stage must be one of 0, 1, 2, 3")

    if zero_stage == 0:
        bytes_per_param = 16.0
    elif zero_stage == 1:
        bytes_per_param = 4.0 + 12.0 / dp_size
    elif zero_stage == 2:
        bytes_per_param = 2.0 + 14.0 / dp_size
    else:
        bytes_per_param = 16.0 / dp_size

    return round(float(param_billions * bytes_per_param), 2)


def pipeline_bubble_fraction(num_stages, microbatches):
    """Compute the GPipe / 1F1B pipeline bubble fraction."""
    if isinstance(num_stages, bool) or not isinstance(num_stages, int) or num_stages < 1:
        raise ValueError("num_stages must be an int >= 1")
    if (
        isinstance(microbatches, bool)
        or not isinstance(microbatches, int)
        or microbatches < 1
    ):
        raise ValueError("microbatches must be an int >= 1")

    bubble = (num_stages - 1) / (microbatches + num_stages - 1)
    return round(float(bubble), 4)


def choose_parallelism_plan(total_gpus, tp_size, pp_size):
    """Build a 3D parallelism mesh plan from total GPUs, TP size, and PP size."""
    for name, value in (
        ("total_gpus", total_gpus),
        ("tp_size", tp_size),
        ("pp_size", pp_size),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be an int >= 1")

    model_replica_gpus = tp_size * pp_size
    if total_gpus % model_replica_gpus != 0:
        raise ValueError("total_gpus must be divisible by tp_size * pp_size")

    return {
        "tp": tp_size,
        "pp": pp_size,
        "dp": total_gpus // model_replica_gpus,
        "model_replica_gpus": model_replica_gpus,
    }
