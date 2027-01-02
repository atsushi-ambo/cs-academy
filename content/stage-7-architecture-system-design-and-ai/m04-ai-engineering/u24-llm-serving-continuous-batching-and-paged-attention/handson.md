# Terminal Lab: PagedAttention, Continuous Batching, and Serving SLOs

Run these Python experiments in your terminal to measure PagedAttention block waste, compare continuous vs static batching, and verify nearest-rank p95 SLO checks.

## Step 1: PagedAttention block table waste

```sh
python3 - <<'EOF'
def kv_cache_blocks_needed(seq_len, block_size):
    if seq_len == 0:
        return {"blocks": 0, "wasted_slots": 0}
    blocks = (seq_len + block_size - 1) // block_size
    return {"blocks": blocks, "wasted_slots": blocks * block_size - seq_len}

for seq_len in [0, 16, 17, 32, 33, 65]:
    res = kv_cache_blocks_needed(seq_len, 16)
    alloc = res["blocks"] * 16
    pct = 0.0 if alloc == 0 else round(res["wasted_slots"] / alloc * 100, 1)
    print(f"seq={seq_len:>2}  blocks={res['blocks']}  wasted={res['wasted_slots']:>2}  waste={pct:>4}%")
EOF
```

Expected output:

```text
seq= 0  blocks=0  wasted= 0  waste= 0.0%
seq=16  blocks=1  wasted= 0  waste= 0.0%
seq=17  blocks=2  wasted=15  waste=46.9%
seq=32  blocks=2  wasted= 0  waste= 0.0%
seq=33  blocks=3  wasted=15  waste=31.2%
seq=65  blocks=5  wasted=15  waste=18.8%
```

Notice that raw waste is capped at `15` slots (less than one 16-token block) no matter how long the sequence grows!

## Step 2: Simulate continuous batching and evaluate p95 SLOs

```sh
python3 - <<'EOF'
import math

def simulate_continuous_batching(requests, max_batch_size):
    pending = [[r["id"], r["decode_steps"]] for r in requests]
    active, next_idx, completion_tick, tick = [], 0, {}, 0
    while active or next_idx < len(pending):
        while len(active) < max_batch_size and next_idx < len(pending):
            active.append(pending[next_idx])
            next_idx += 1
        tick += 1
        still = []
        for req_id, rem in active:
            rem -= 1
            if rem == 0:
                completion_tick[req_id] = tick
            else:
                still.append([req_id, rem])
        active = still
    return {"total_ticks": tick, "completion_tick": completion_tick}

def estimate_serving_slo(ttft_ms_list, tpot_ms_list, ttft_slo_ms, tpot_slo_ms):
    st, sp = sorted(ttft_ms_list), sorted(tpot_ms_list)
    p95_ttft = float(st[math.ceil(0.95 * len(st)) - 1])
    p95_tpot = float(sp[math.ceil(0.95 * len(sp)) - 1])
    return {"p95_ttft_ms": p95_ttft, "p95_tpot_ms": p95_tpot, "meets_slo": p95_ttft <= ttft_slo_ms and p95_tpot <= tpot_slo_ms}

reqs = [{"id": "a", "decode_steps": 2}, {"id": "b", "decode_steps": 4}, {"id": "c", "decode_steps": 1}]
print("continuous:", simulate_continuous_batching(reqs, 2))
print("slo:", estimate_serving_slo(list(range(1, 21)), [10, 12, 15, 18, 20], 19.0, 20.0))
EOF
```

Expected output:

```text
continuous: {'total_ticks': 4, 'completion_tick': {'a': 2, 'c': 3, 'b': 4}}
slo: {'p95_ttft_ms': 19.0, 'p95_tpot_ms': 20.0, 'meets_slo': True}
```

## Step 3: 壊して観察する (Break and observe)

1. In Step 1, replace `(seq_len + block_size - 1) // block_size` with `seq_len // block_size` and rerun. Observe how `seq=17`, `33`, and `65` under-allocate blocks and report negative `wasted_slots`!
2. In Step 2, replace `math.ceil(0.95 * len(st)) - 1` with `int(0.95 * len(st))` and rerun. Watch `p95_ttft_ms` jump from `19.0` to `20.0` and flip `meets_slo` to `False`!
3. Change `reqs` in Step 2 so `c` has `decode_steps=3` and verify that `c` finishes at tick `5` and `total_ticks` becomes `5`.

## Checklist

- [ ] You saw `wasted_slots` bounded at `15` for `block_size=16`.
- [ ] You observed continuous batching finishing `[a:2, b:4, c:1]` in `4` ticks instead of `5`.
- [ ] You completed all three 壊して観察する edits and verified the resulting failure modes.
