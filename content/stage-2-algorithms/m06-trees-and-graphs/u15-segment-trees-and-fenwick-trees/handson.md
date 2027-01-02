# Terminal Lab: Fenwick Trees, Segment Trees, and Inversions

Use `python3` in your terminal to inspect which intervals each Fenwick slot covers, trace iterative segment tree updates, and benchmark O(n log n) inversion counting.

## Step 1: Visualize Fenwick tree block spans and test queries

```sh
python3 - <<'EOF'
values = [3, 1, 4, 1, 5, 9, 2, 6]
n = len(values)
bit = [0] * (n + 1)
for i, v in enumerate(values, 1):
    bit[i] += v
    parent = i + (i & -i)
    if parent <= n:
        bit[parent] += bit[i]

for i in range(1, n + 1):
    span = i & -i
    print(f"bit[{i}] covers indices [{i - span + 1}..{i}] (len {span}) = {bit[i]}")

def prefix(k):
    s = 0
    while k > 0:
        s += bit[k]
        k -= k & -k
    return s

print("sum[2..5]:", prefix(6) - prefix(2), "expected:", sum(values[2:6]))
EOF
```

## Step 2: Benchmark O(n log n) inversion counting

```sh
python3 - <<'EOF'
import time

def count_inversions(nums):
    ranks = {v: i + 1 for i, v in enumerate(sorted(set(nums)))}
    m = len(ranks)
    bit = [0] * (m + 1)
    invs = 0
    for seen, x in enumerate(nums):
        r = ranks[x]
        k = r
        le = 0
        while k > 0:
            le += bit[k]
            k -= k & -k
        invs += seen - le
        i = r
        while i <= m:
            bit[i] += 1
            i += i & -i
    return invs

print("inversions([3, 1, 2]):", count_inversions([3, 1, 2]))
big = [(i * 97) % 50000 for i in range(25_000)]
t0 = time.perf_counter()
ans = count_inversions(big)
t1 = time.perf_counter()
print(f"inversions(25,000 items) = {ans} in {(t1 - t0) * 1000:.2f} ms")
EOF
```

## Step 3: 壊して観察する（Break and observe）

1. In Step 1, change `prefix(6) - prefix(2)` to `prefix(6) - prefix(3)`. Observe that `values[2]` (`4`) gets silently dropped!
2. In Step 2, change `k = r` to `k = r - 1` and run `count_inversions([2, 2, 1, 2])`. Notice how equal pairs `(2, 2)` get mistakenly counted as inversions (`5` instead of `2`)!
3. Test `count_inversions([5, 4, 3, 2, 1])` and confirm it equals `5 * 4 // 2 = 10`.

## Checklist

- [ ] You printed every Fenwick slot's exact `[start..end]` span and length.
- [ ] You counted inversions for 25,000 items in tens of milliseconds.
- [ ] You tested all break-and-observe edits and can explain the off-by-one bugs.
