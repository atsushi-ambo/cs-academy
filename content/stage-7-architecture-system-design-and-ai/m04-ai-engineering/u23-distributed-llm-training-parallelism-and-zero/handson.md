# Terminal Lab: ZeRO Memory Math, Pipeline Bubbles, and 3D Meshes

Run these short Python experiments in your terminal to explore how ZeRO sharding, microbatching, and 3D parallelism layouts behave as cluster sizes scale.

## Step 1: Print a ZeRO model state table (7B and 70B)

```sh
python3 - <<'EOF'
def zero_memory_per_gpu_gb(param_billions, dp_size, zero_stage):
    if zero_stage == 0:
        bpp = 16.0
    elif zero_stage == 1:
        bpp = 4.0 + 12.0 / dp_size
    elif zero_stage == 2:
        bpp = 2.0 + 14.0 / dp_size
    else:
        bpp = 16.0 / dp_size
    return round(float(param_billions * bpp), 2)

for model_b, dps in [(7, [1, 4, 8]), (70, [8, 32, 64])]:
    print(f"=== {model_b}B model ===")
    for dp in dps:
        vals = [zero_memory_per_gpu_gb(model_b, dp, s) for s in (0, 1, 2, 3)]
        print(f"dp={dp:>2}  S0={vals[0]:>7}  S1={vals[1]:>7}  S2={vals[2]:>7}  S3={vals[3]:>7}")
EOF
```

Expected output:

```text
=== 7B model ===
dp= 1  S0=  112.0  S1=  112.0  S2=  112.0  S3=  112.0
dp= 4  S0=  112.0  S1=   49.0  S2=   38.5  S3=   28.0
dp= 8  S0=  112.0  S1=   38.5  S2=  26.25  S3=   14.0
=== 70B model ===
dp= 8  S0= 1120.0  S1=  385.0  S2=  262.5  S3=  140.0
dp=32  S0= 1120.0  S1= 306.25  S2= 170.62  S3=   35.0
dp=64  S0= 1120.0  S1= 293.12  S2= 155.31  S3=   17.5
```

Notice how moving from Stage 0 to Stage 1 saves the single biggest jump (shrinking the 12-byte optimizer state), while Stage 3 continues driving memory down linearly with `dp`.

## Step 2: Sweep pipeline bubble fraction and build a 3D mesh

```sh
python3 - <<'EOF'
def pipeline_bubble_fraction(num_stages, microbatches):
    return round((num_stages - 1) / (microbatches + num_stages - 1), 4)

def choose_parallelism_plan(total_gpus, tp_size, pp_size):
    replica = tp_size * pp_size
    if total_gpus % replica != 0:
        raise ValueError(f"{total_gpus} not divisible by {replica}")
    return {"tp": tp_size, "pp": pp_size, "dp": total_gpus // replica, "model_replica_gpus": replica}

for m in [1, 4, 8, 12, 32]:
    print(f"p=4 m={m:>2}  bubble={pipeline_bubble_fraction(4, m):.4f}")

print("plan(64, 4, 2):", choose_parallelism_plan(64, 4, 2))
print("plan(32, 8, 4):", choose_parallelism_plan(32, 8, 4))
EOF
```

## Step 3: 壊して観察する (Break and observe)

1. In Step 1, change Stage 1 from `4.0 + 12.0 / dp_size` to `2.0 + 14.0 / dp_size` and rerun. Confirm that Stage 1 and Stage 2 now print identical numbers and underestimate Stage 1 memory!
2. In Step 2, change `(num_stages - 1) / (microbatches + num_stages - 1)` to `(num_stages - 1) / microbatches` and rerun. Observe what `p=4 m=1` prints (`3.0000`, an impossible 300% bubble!).
3. Try calling `choose_parallelism_plan(24, 4, 4)` and observe the `ValueError` caught by the divisibility check.

## Checklist

- [ ] You printed the 7B and 70B ZeRO tables across Stages 0–3.
- [ ] You watched the 4-stage bubble shrink from `0.7500` (`m=1`) down to `0.0857` (`m=32`).
- [ ] You completed all three 壊して観察する edits and saw why each guard matters.
