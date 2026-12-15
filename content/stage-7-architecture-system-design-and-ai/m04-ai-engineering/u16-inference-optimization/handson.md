# Hands-on · model KV cache, quantization headroom, and continuous batching

This is optional. Run the snippet below with `python3` to compare MHA vs GQA KV footprints and
static vs continuous batching utilization.

```sh
python3 - <<'PY'
layers, head_dim, seq_len, elem_bytes = 32, 128, 4096, 2
for label, kv_heads in (("MHA (32 kv)", 32), ("GQA (8 kv)", 8)):
    seq_gb = (2 * seq_len * layers * kv_heads * head_dim * elem_bytes) / 1e9
    print(f"{label:12s} | 1 seq @ 4k ctx = {seq_gb:.3f} GB")

for label, bits in (("FP16", 16), ("INT8", 8), ("INT4", 4)):
    weights_gb = 70.0 * (bits / 8.0)
    free_for_kv = max(0.0, 80.0 - weights_gb - 4.0)
    print(f"70B {label:4s} | weights={weights_gb:5.1f} GB | free KV headroom={free_for_kv:4.1f} GB")

lengths = [2, 6, 4]
queue, active, steps = list(lengths), [], 0
while queue or active:
    while queue and len(active) < 2:
        active.append(queue.pop(0))
    steps += 1
    active = [rem - 1 for rem in active if rem > 1]
print(f"Continuous batch steps={steps}, utilization={sum(lengths)/(steps*2):.2f}")
PY
```

Expect GQA to reduce per-sequence KV cache by 4x and continuous batching to finish `[2, 6, 4]` in
`6` steps with `1.00` utilization.

- [ ] Run the script and compare `MHA` vs `GQA` KV cache per 4k-token sequence.
- [ ] Double `seq_len` to `8192` and verify KV cache scales linearly.
- [ ] Change `lengths` to `[1, 10, 1, 1]` to see a larger gap between static and continuous batching.
