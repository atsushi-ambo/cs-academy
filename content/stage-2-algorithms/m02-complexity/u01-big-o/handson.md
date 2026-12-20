# Hands-on: Counting operations and Big-O scaling

Work in a scratch folder outside the course repository using Python 3.10+.

## 1. Measure doubling ratios with an operation counter

Save this script as `bigo_lab.py` and run `python3 bigo_lab.py`:

```python
def measure(n):
    const_ops = 1
    two_passes = 0
    for _ in range(n):
        two_passes += 1
    for _ in range(n):
        two_passes += 1
    pair_ops = 0
    for i in range(n):
        for j in range(i + 1, n):
            pair_ops += 1
    return const_ops, two_passes, pair_ops

for n in (0, 1, 10, 20, 40, 80):
    c1, c2, c3 = measure(n)
    print(f"n={n:<2} const={c1} two_passes={c2:<3} pairs={c3}")
```

Expected output:

```text
n=0  const=1 two_passes=0   pairs=0
n=1  const=1 two_passes=2   pairs=0
n=10 const=1 two_passes=20  pairs=45
n=20 const=1 two_passes=40  pairs=190
n=40 const=1 two_passes=80  pairs=780
n=80 const=1 two_passes=160 pairs=3160
```

Watch the doubling ratio from `n = 40` to `n = 80`: `const` stays `1`, `two_passes` doubles (`80 -> 160`, 2×), and `pairs` jumps roughly 4× (`780 -> 3160`, ratio `4.05`)—even though the inner loop only visits `i + 1 .. n - 1` (`n(n - 1) / 2` checks).

## 2. Two independent inputs (`a` and `b`) and edge cases

Run this snippet to verify why two independent lists give `O(a + a × b)` rather than `O(n²)`:

```bash
python3 -c '
def scan_places(rows, places):
    checks = 0
    for _ in rows:
        checks += 1
        for _ in places:
            checks += 1
    return checks

print("a=3, b=5 ->", scan_places(range(3), range(5)))
print("a=0, b=5 ->", scan_places(range(0), range(5)))
print("a=3, b=0 ->", scan_places(range(3), range(0)))
'
```

Expected output:

```text
a=3, b=5 -> 18
a=0, b=5 -> 0
a=3, b=0 -> 3
```

When `b == 0`, the outer loop still performs `a` checks (`3 + 3 × 0 = 3`).

## セルフチェック（日本語）

- [ ] `n` を 2 倍にしたとき、`O(1)` は不変、`O(n)` は 2 倍、`O(n²)` は約 4 倍に増えることを実測値で確認した。
- [ ] 三角形ループ（`j = i + 1 .. n-1`）も `n(n-1)/2` 回で `O(n²)` になる理由を説明できる。
- [ ] 2入力（`a` と `b`）のループで `b = 0` のときに外側の `a` 回が残ること（`a + a × b`）を確認した。
