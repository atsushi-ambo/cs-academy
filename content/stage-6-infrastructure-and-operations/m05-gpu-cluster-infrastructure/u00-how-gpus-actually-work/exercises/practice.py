"""Exercises for GPU fundamentals: thread mapping, tiling, and LLM decode."""


def map_thread_to_pixel(block_idx, block_dim, thread_idx, width, height):
    """Map a 2D CUDA thread coordinate to an image pixel coordinate (x, y).

    Args:
        block_idx: (bx, by) tuple of non-negative integers.
        block_dim: (bdx, bdy) tuple of positive integers (threads per block).
        thread_idx: (tx, ty) tuple of non-negative integers.
        width: Image width in pixels (must be > 0).
        height: Image height in pixels (must be > 0).

    Returns:
        (x, y) if 0 <= x < width and 0 <= y < height, otherwise None.

    Raises:
        ValueError: If width <= 0, height <= 0, or any block_dim component <= 0.
    """
    raise NotImplementedError("Implement map_thread_to_pixel")


def estimate_tiled_blur_loads(image_w, image_h, tile_w, tile_h, radius):
    """Compare naive vs shared-memory tiled global pixel reads for a box blur.

    The filter window is (2 * radius + 1) x (2 * radius + 1).
    Naive execution reads every neighbor directly from global memory for each
    output pixel. Tiled execution partitions the image into tile_w x tile_h
    regions and loads each tile's clamped halo box once into shared memory:
        [max(0, x0 - radius), min(image_w, x1 + radius))
        [max(0, y0 - radius), min(image_h, y1 + radius))

    Returns:
        Dict with keys:
        - "naive_reads": int
        - "tiled_reads": int
        - "reduction_factor": round(naive_reads / tiled_reads, 2)

    Raises:
        ValueError: If image_w, image_h, tile_w, or tile_h <= 0, or radius < 0.
    """
    raise NotImplementedError("Implement estimate_tiled_blur_loads")


def simulate_prefill_and_decode(prompt_tokens, output_tokens, attention_parallel_width):
    """Model parallel LLM prefill waves versus sequential token-by-token decode.

    Args:
        prompt_tokens: Number of input prompt tokens (> 0).
        output_tokens: Number of generated output tokens (>= 0).
        attention_parallel_width: Prompt tokens processed per parallel wave (> 0).

    Returns:
        Dict with keys:
        - "prefill_waves": ceil(prompt_tokens / attention_parallel_width)
        - "decode_steps": output_tokens
        - "total_kv_reads": sum(prompt_tokens + k - 1 for k in range(1, output_tokens + 1))
        - "serial_token_steps": 1 + output_tokens

    Raises:
        ValueError: If prompt_tokens <= 0, output_tokens < 0, or attention_parallel_width <= 0.
    """
    raise NotImplementedError("Implement simulate_prefill_and_decode")
