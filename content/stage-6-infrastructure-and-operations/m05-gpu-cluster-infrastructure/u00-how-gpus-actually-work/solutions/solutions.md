# Solutions for How GPUs Actually Work: Parallelism, CUDA, Memory Hierarchy, and LLMs

## `map_thread_to_pixel`

First validate that `width`, `height`, and both components of `block_dim` are strictly positive, raising `ValueError` otherwise. Compute the global 2D coordinates with `x = bx * bdx + tx` and `y = by * bdy + ty`. Because GPU grids are commonly rounded up to whole thread blocks, apply the bounds guard `0 <= x < width and 0 <= y < height` and return `None` for any out-of-range padding thread.

## `estimate_tiled_blur_loads`

Validate that image and tile dimensions are positive and `radius >= 0`. Naive execution fetches the full `(2 * radius + 1) ** 2` neighborhood from global VRAM for every output pixel. For tiled execution, step across the image in `tile_w x tile_h` regions, expand each region by `radius` clamped to `[0, image_w)` and `[0, image_h)`, and accumulate the unique halo-box pixels loaded once into shared memory. Divide `naive_reads / tiled_reads` and round to two decimal places to measure bandwidth savings.

## `simulate_prefill_and_decode`

Validate `prompt_tokens > 0`, `output_tokens >= 0`, and `attention_parallel_width > 0`. Compute `prefill_waves` using integer ceiling division `(prompt_tokens + attention_parallel_width - 1) // attention_parallel_width` because the entire prompt is already known and can be evaluated in parallel. During autoregressive decoding, each output token `k` (from `1` to `output_tokens`) depends on the previous token and scans the growing KV cache of length `prompt_tokens + k - 1`, so `decode_steps` equals `output_tokens` and `serial_token_steps` equals `1 + output_tokens`.
