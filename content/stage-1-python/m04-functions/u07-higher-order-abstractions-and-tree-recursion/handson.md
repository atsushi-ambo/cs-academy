# Terminal Lab: Pipelines, Memoized Partitions, and Tree Recursion

Use `python3` in your terminal to observe how function pipelines stay pure across repeated calls, compare naive vs memoized tree recursion speed, and verify recursive tree folding.

## Step 1: Test left-to-right pipeline composition

```sh
python3 - <<'EOF'
def compose_pipeline(funcs):
    stages = tuple(funcs)
    def run(value):
        for fn in stages:
            value = fn(value)
        return value
    return run

ops = [lambda x: x + 3, lambda x: x * 2, lambda x: x - 1]
pipe = compose_pipeline(ops)
print("pipe(5):", pipe(5))
ops.clear()
print("after clear, pipe(5):", pipe(5))
print("empty pipe(42):", compose_pipeline([])(42))
EOF
```

Expected output:

```text
pipe(5): 15
after clear, pipe(5): 15
empty pipe(42): 42
```

Notice that clearing `ops` did not break `pipe` because `compose_pipeline` saved `tuple(funcs)`!

## Step 2: Compare naive vs memoized `count_partitions`

```sh
python3 - <<'EOF'
import time

def partitions_naive(n, m):
    if n == 0:
        return 1
    if n < 0 or m <= 0:
        return 0
    return partitions_naive(n - m, m) + partitions_naive(n, m - 1)

def partitions_memo(n, m):
    memo = {}
    def solve(rem, limit):
        if rem == 0:
            return 1
        if rem < 0 or limit <= 0:
            return 0
        key = (rem, limit)
        if key not in memo:
            memo[key] = solve(rem - limit, limit) + solve(rem, limit - 1)
        return memo[key]
    return solve(n, m)

for n in [10, 25, 35]:
    t0 = time.perf_counter()
    a = partitions_naive(n, n)
    t1 = time.perf_counter()
    b = partitions_memo(n, n)
    t2 = time.perf_counter()
    print(f"n={n:2d}  ans={b:5d}  naive={(t1-t0)*1000:7.2f}ms  memo={(t2-t1)*1000:5.2f}ms  same={a==b}")
EOF
```

## Step 3: 壊して観察する（Break and observe）

1. In Step 1, remove `stages = tuple(funcs)` and iterate directly over `funcs`. Run it again and observe what happens to `after clear, pipe(5)`!
2. In Step 2, change `if rem == 0: return 1` to `return 0` in `partitions_memo`. Watch every single partition count collapse to `0`.
3. Change `solve(rem - limit, limit)` to `solve(rem - limit, limit - 1)`. Explain why the count drops (it forbids reusing the same integer part—counting distinct partitions instead!).

## Checklist

- [ ] You verified `pipe(5)` still prints `15` even after `ops.clear()`.
- [ ] You observed memoized `partitions_memo(35, 35)` finishing dramatically faster than naive recursion.
- [ ] You tested all three break-and-observe edits and can explain each difference.
