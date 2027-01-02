def zero_memory_per_gpu_gb(param_billions, dp_size, zero_stage):
    """Estimate per-GPU model state memory (decimal GB) for mixed-precision AdamW.

    Mixed-precision AdamW stores 16 bytes per parameter before sharding:
        - weights (fp16/bf16): 2 bytes/param
        - gradients (fp16/bf16): 2 bytes/param
        - optimizer states (fp32 master + m + v): 12 bytes/param

    ZeRO sharding across dp_size data-parallel ranks:
        - stage 0: 16 * P
        - stage 1: (4 + 12 / dp_size) * P
        - stage 2: (2 + 14 / dp_size) * P
        - stage 3: (16 / dp_size) * P

    Validation:
        - param_billions must be a positive finite number (not bool)
        - dp_size must be an int >= 1 (not bool)
        - zero_stage must be an int in (0, 1, 2, 3) (not bool)
    Raise ValueError on invalid inputs. Return a float rounded to 2 decimals.

    Examples:
        zero_memory_per_gpu_gb(7, 1, 0) -> 112.0
        zero_memory_per_gpu_gb(7, 4, 1) -> 49.0
        zero_memory_per_gpu_gb(7, 8, 3) -> 14.0
    """
    raise NotImplementedError("Implement zero_memory_per_gpu_gb")


def pipeline_bubble_fraction(num_stages, microbatches):
    """Compute the GPipe / 1F1B pipeline bubble fraction.

    Formula:
        (p - 1) / (m + p - 1)
    where p = num_stages and m = microbatches.

    Validation:
        - num_stages must be an int >= 1 (not bool)
        - microbatches must be an int >= 1 (not bool)
    Raise ValueError on invalid inputs. Return a float rounded to 4 decimals.

    Examples:
        pipeline_bubble_fraction(1, 8) -> 0.0
        pipeline_bubble_fraction(4, 12) -> 0.2
        pipeline_bubble_fraction(4, 4) -> 0.4286
    """
    raise NotImplementedError("Implement pipeline_bubble_fraction")


def choose_parallelism_plan(total_gpus, tp_size, pp_size):
    """Build a 3D parallelism mesh plan from total GPUs, TP size, and PP size.

    Validation:
        - total_gpus, tp_size, pp_size must be ints >= 1 (not bool)
        - total_gpus must be evenly divisible by (tp_size * pp_size)
    Raise ValueError on invalid inputs.

    Return:
        {
            "tp": tp_size,
            "pp": pp_size,
            "dp": total_gpus // (tp_size * pp_size),
            "model_replica_gpus": tp_size * pp_size,
        }
    """
    raise NotImplementedError("Implement choose_parallelism_plan")
