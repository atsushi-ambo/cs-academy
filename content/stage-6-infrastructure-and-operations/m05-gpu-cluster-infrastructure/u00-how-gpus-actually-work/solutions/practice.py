"""Reference solutions for GPU fundamentals exercises."""


def map_thread_to_pixel(block_idx, block_dim, thread_idx, width, height):
    """Map a 2D CUDA thread coordinate to an image pixel coordinate (x, y)."""
    bx, by = block_idx
    bdx, bdy = block_dim
    tx, ty = thread_idx
    if width <= 0 or height <= 0 or bdx <= 0 or bdy <= 0:
        raise ValueError("width, height, and block_dim components must be positive")
    x = bx * bdx + tx
    y = by * bdy + ty
    if 0 <= x < width and 0 <= y < height:
        return (x, y)
    return None


def estimate_tiled_blur_loads(image_w, image_h, tile_w, tile_h, radius):
    """Compare naive vs shared-memory tiled global pixel reads for a box blur."""
    if image_w <= 0 or image_h <= 0 or tile_w <= 0 or tile_h <= 0 or radius < 0:
        raise ValueError("image and tile dimensions must be positive and radius non-negative")
    kernel_side = 2 * radius + 1
    naive_reads = image_w * image_h * kernel_side * kernel_side
    tiled_reads = 0
    for y0 in range(0, image_h, tile_h):
        y1 = min(image_h, y0 + tile_h)
        hy0 = max(0, y0 - radius)
        hy1 = min(image_h, y1 + radius)
        for x0 in range(0, image_w, tile_w):
            x1 = min(image_w, x0 + tile_w)
            hx0 = max(0, x0 - radius)
            hx1 = min(image_w, x1 + radius)
            tiled_reads += (hx1 - hx0) * (hy1 - hy0)
    return {
        "naive_reads": naive_reads,
        "tiled_reads": tiled_reads,
        "reduction_factor": round(naive_reads / tiled_reads, 2),
    }


def simulate_prefill_and_decode(prompt_tokens, output_tokens, attention_parallel_width):
    """Model parallel LLM prefill waves versus sequential token-by-token decode."""
    if prompt_tokens <= 0 or output_tokens < 0 or attention_parallel_width <= 0:
        raise ValueError("prompt_tokens and attention_parallel_width must be positive; output_tokens >= 0")
    prefill_waves = (prompt_tokens + attention_parallel_width - 1) // attention_parallel_width
    decode_steps = output_tokens
    total_kv_reads = sum(prompt_tokens + k - 1 for k in range(1, output_tokens + 1))
    serial_token_steps = 1 + output_tokens
    return {
        "prefill_waves": prefill_waves,
        "decode_steps": decode_steps,
        "total_kv_reads": total_kv_reads,
        "serial_token_steps": serial_token_steps,
    }
