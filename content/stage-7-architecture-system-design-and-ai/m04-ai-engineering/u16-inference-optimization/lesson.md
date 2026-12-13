# Inference optimization: KV cache, quantization, and batching

## Why this matters

Serving an LLM in production is two different workloads sharing one GPU: **prefill** processes
the entire prompt in parallel (compute-bound, governing **TTFT**), while **decode** emits one token
at a time (memory-bandwidth-bound, governing **TPOT**). Without **KV caching**, **quantization**,
and **continuous batching**, latency spikes and GPU utilization collapses below 20%.

## KV cache, GQA, and quantization

```text
GPU VRAM = static weights + KV cache (grows with batch * seq_len) + activations
```

- **KV cache** stores past Key and Value tensors (`2 * batch * seq_len * layers * kv_heads * head_dim * dtype_bytes`).
- **Grouped-query attention (GQA)** shares fewer `kv_heads` (for example `8` instead of `32`) across query heads, shrinking KV cache memory 4x.
- **Weight quantization** (FP16 -> INT8 -> INT4) shrinks static weights and cuts the bytes streamed from HBM per decode token, improving both batch capacity and TPOT.

## Continuous vs static batching

In static batching, fast requests wait idly until the longest request in the batch finishes.
**Continuous batching** schedules at each decode step: as soon as one sequence emits EOS, a queued
request claims its slot immediately.

## Example

```python
decode_lengths = [2, 6, 4]
# Static batch size 2: batch 1 takes 6 steps, batch 2 takes 4 steps -> 10 total steps
# Continuous batching: step 1-2 [r0, r1], step 3-6 [r2, r1] -> 6 total steps
print("Static util:", 12 / (10 * 2), "Continuous util:", 12 / (6 * 2))
```

Continuous batching raises slot utilization from `0.6` to `1.0` on the exact same requests.

## Common mistakes

- Sizing GPU memory only for model weights and forgetting that KV cache explodes at long contexts and large batch sizes.
- Assuming INT4 weight quantization automatically speeds up *prefill*: prefill is FLOP-bound, whereas decode benefits most because it is bandwidth-bound.
- Mixing long 32k prefills in one unchunked pass with active decode batches, stalling TPOT for every interactive user.

## At work

Measure TTFT and TPOT separately under realistic prompt/output length distributions, cap `max_model_len`
to match actual traffic, and combine GQA + quantized weights + chunked prefill with continuous
batching before adding extra GPUs.

## Summary

Size KV cache accurately, compress weights with quantization to unlock bandwidth and headroom, and
use iteration-level continuous batching so finished requests never stall the batch.

### Model answer

Prefill processes all prompt tokens in parallel and is compute-bound (driving TTFT), whereas decode
generates one token per step and is memory-bandwidth-bound (driving TPOT). Combining GQA with INT4
quantization shrinks both per-token KV cache size and static weight bytes, leaving far more VRAM
headroom to hold concurrent sequences. Continuous batching frees finished request slots at every
decode step instead of padding to the longest sequence in a batch, lifting GPU utilization and
cutting queue latency.
