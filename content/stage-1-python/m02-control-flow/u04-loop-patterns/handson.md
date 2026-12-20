# Hands-on: Experiment with loop patterns and list filtering

Run these commands with `python3 -c` in your terminal to test counting, summing, early-stop search, nested loops, and safe list filtering.

## 1. Count, sum, and search with early exit

Compare counting matches, summing their values, and stopping at the first match:

```sh
python3 -c '
sizes = [2, 12, 18, 5]
count = 0
total = 0
for s in sizes:
    if s >= 10:
        count += 1
        total += s
print("count:", count, "total:", total)

def find_first_large(items, cutoff):
    for i, val in enumerate(items):
        if val >= cutoff:
            return i
    return -1

print("first >= 10 index:", find_first_large(sizes, 10))
print("first >= 50 index:", find_first_large(sizes, 50))
'
```

Expected output:

```text
count: 2 total: 30
first >= 10 index: 1
first >= 50 index: -1
```

## 2. Nested loops with an empty row

Trace how an outer loop handles an empty inner list without crashing:

```sh
python3 -c '
rows = [[4, 7], [], [9]]
flat = []
for row_idx, row in enumerate(rows):
    print("visiting row", row_idx, row)
    for item in row:
        flat.append(item)
print("flat:", flat)
'
```

Expected output:

```text
visiting row 0 [4, 7]
visiting row 1 []
visiting row 2 [9]
flat: [4, 7, 9]
```

## 3. Edge-case experiment: in-place `remove()` vs fresh list

See why mutating a list while iterating skips adjacent items, while building a fresh list keeps every result intact:

```sh
python3 -c '
bad = [2, 4, 6, 7]
for x in bad:
    if x % 2 == 0:
        bad.remove(x)
print("mutated in place (BUG):", bad)

nums = [2, 4, 6, 7]
good = []
for x in nums:
    if x % 2 != 0:
        good.append(x)
print("fresh filtered list   :", good)
'
```

Expected output:

```text
mutated in place (BUG): [4, 7]
fresh filtered list   : [7]
```

When `2` was removed at index `0`, `4` shifted into index `0` and the loop jumped to index `1` (`6`), skipping `4`!

## セルフチェック（日本語）

- [ ] 探索パターンで「見つからない場合の戻り値（`-1` など）」をループの**外（後）**に置く理由を説明できる。
- [ ] 二重ループで内側のリストが空 `[]` でも、外側ループが問題なく次の行へ進むことを確認した。
- [ ] イテレーション中に `remove()` で要素を削除すると隣の要素がスキップされる現象を再現し、新しいリストへ `append()` する安全な方法を確認した。
