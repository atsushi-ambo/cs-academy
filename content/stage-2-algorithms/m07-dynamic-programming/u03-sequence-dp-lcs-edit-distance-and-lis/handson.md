# Terminal Lab: DP Grids and O(n log n) LIS

Run these experiments with `python3` to print full edit-distance tables, double-check rolling-array LCS against 2D DP, and observe how `bisect_left` differs from `bisect_right`.

## Step 1: Print the full edit distance grid

```sh
python3 - <<'EOF'
def print_edit_grid(s, t):
    dp = [[0] * (len(t) + 1) for _ in range(len(s) + 1)]
    for i in range(len(s) + 1):
        dp[i][0] = i
    for j in range(len(t) + 1):
        dp[0][j] = j
    for i in range(1, len(s) + 1):
        for j in range(1, len(t) + 1):
            cost = 0 if s[i - 1] == t[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost)
    print("      " + "  ".join(["_"] + list(t)))
    for i, row in enumerate(dp):
        label = "_" if i == 0 else s[i - 1]
        print(f"  {label}   " + "  ".join(str(v) for v in row))
    print(f"distance({s!r}, {t!r}) = {dp[-1][-1]}")

print_edit_grid("flaw", "lawn")
print()
print_edit_grid("kitten", "sitting")
EOF
```

Expected final distances: `distance('flaw', 'lawn') = 2` and `distance('kitten', 'sitting') = 3`.

## Step 2: Benchmark O(n log n) LIS and verify LCS

```sh
python3 - <<'EOF'
import bisect, time

def lis(nums):
    tails = []
    for x in nums:
        pos = bisect.bisect_left(tails, x)
        if pos == len(tails):
            tails.append(x)
        else:
            tails[pos] = x
    return len(tails)

sample = [10, 9, 2, 5, 3, 7, 101, 18]
print("LIS sample:", lis(sample))

big = [(i * 37) % 10007 for i in range(20_000)]
t0 = time.perf_counter()
ans = lis(big)
t1 = time.perf_counter()
print(f"LIS(20,000 items) = {ans} in {(t1 - t0) * 1000:.2f} ms")
EOF
```

## Step 3: 壊して観察する（Break and observe）

1. In Step 1, comment out the two border loops (`dp[i][0] = i` and `dp[0][j] = j`). Rerun and watch `distance('flaw', 'lawn')` drop incorrectly!
2. In Step 2, change `bisect.bisect_left` to `bisect.bisect_right` and test `lis([2, 2, 2, 3])`. Observe how it returns `4` instead of `2`.
3. Test `lis([3, 5, 1, 6])` while printing `tails` on every iteration to verify `tails` becomes `[1, 5, 6]`.

## Checklist

- [ ] You printed both edit-distance grids and saw distances `2` and `3`.
- [ ] You ran `lis` on 20,000 items in just a few milliseconds.
- [ ] You observed both bugs in the break-and-observe step.
