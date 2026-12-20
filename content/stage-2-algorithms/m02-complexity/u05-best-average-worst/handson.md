# Hands-on: Best, average, and worst case experiments

Work in a scratch folder outside the course repository using Python 3.10+.

## 1. Measure best, worst, and uniform-hit average at fixed `n = 8`

Save this script as `cases_lab.py` and run `python3 cases_lab.py`:

```python
def scan_count(codes, target):
    checks = 0
    for i, code in enumerate(codes):
        checks += 1
        if code == target:
            return i, checks
    return -1, checks

codes = ["A", "B", "C", "D", "E", "F", "G", "H"]
print("best:", scan_count(codes, "A"))
print("worst hit:", scan_count(codes, "H"))
print("miss:", scan_count(codes, "Z"))
print("empty:", scan_count([], "A"))

avg_hit = sum(scan_count(codes, c)[1] for c in codes) / len(codes)
print("uniform hit avg:", avg_hit, "formula:", (len(codes) + 1) / 2)
```

Expected output:

```text
best: (0, 1)
worst hit: (7, 8)
miss: (-1, 8)
empty: (-1, 0)
uniform hit avg: 4.5 formula: 4.5
```

## 2. How changing the traffic model shifts the average

Run this CLI check to compare three models on the same 8-element list (`100%` uniform hits, `50%` uniform hits / `50%` misses, and a buggy scan without early exit):

```bash
python3 -c '
def scan_count(codes, target):
    checks = 0
    for code in codes:
        checks += 1
        if code == target:
            return checks
    return checks

def no_early_exit(codes, target):
    checks, found = 0, False
    for code in codes:
        checks += 1
        if code == target:
            found = True
    return checks

codes = list("ABCDEFGH")
queries_50_50 = codes + ["MISSING"] * 8
avg_50_50 = sum(scan_count(codes, q) for q in queries_50_50) / len(queries_50_50)
print("50% hit / 50% miss avg:", avg_50_50, "expected:", 0.5 * 4.5 + 0.5 * 8)
print("no early exit on first item:", no_early_exit(codes, "A"))
print("duplicates stop at first match:", scan_count(["X", "A", "A"], "A"))
'
```

Expected output:

```text
50% hit / 50% miss avg: 6.25 expected: 6.25
no early exit on first item: 8
duplicates stop at first match: 2
```

## セルフチェック（日本語）

- [ ] 同じ配列長 `n = 8` で最良（1回）・最悪（8回）・一様ヒット平均（4.5回）を実測で確認した。
- [ ] 失敗クエリが半分混ざるモデルでは平均が `(n + 1) / 2`（4.5）から `6.25` に変わることを確認した。
- [ ] 早期終了を消すと先頭ヒットでも `n` 回かかること、および空リストでは `0` 回になることを確認した。
