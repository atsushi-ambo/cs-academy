# Hands-on: Measure row-major indexing and dynamic array resizes

Open a Python 3 REPL (`python3`) and run these experiments to verify 2D-to-1D flat indexing and doubling-array copy counts.

## Experiment 1: Row-major flat indexing (`row * cols + col`)

```python
>>> rows, cols = 2, 3
>>> cells = [10, 11, 12, 13, 14, 15]
>>> [cells[r * cols + c] for r in range(rows) for c in range(cols)]
[10, 11, 12, 13, 14, 15]
>>> cells[1 * cols + 2]
15
>>> # Update row 1, col 0 in O(1) without touching other slots
>>> cells[1 * cols + 0] = 99
>>> cells
[10, 11, 12, 99, 14, 15]
```

Expected output: `cells[1 * cols + 2]` returns `15`, and updating `row=1, col=0` sets index `3` to `99`.

## Experiment 2: Track capacity and copies in a doubling array

```python
>>> slots = [None]
>>> size, copies = 0, 0
>>> for value in range(9):
...     if size == len(slots):
...         bigger = [None] * (2 * len(slots))
...         for i in range(size):
...             bigger[i] = slots[i]
...             copies += 1
...         slots = bigger
...         print(f"resize at size={size} -> new capacity={len(slots)}, total copies={copies}")
...     slots[size] = value
...     size += 1
...
resize at size=1 -> new capacity=2, total copies=1
resize at size=2 -> new capacity=4, total copies=3
resize at size=4 -> new capacity=8, total copies=7
resize at size=8 -> new capacity=16, total copies=15
>>> size, len(slots), copies
(9, 16, 15)
```

Expected output: resizes trigger only when `size == len(slots)` (at sizes 1, 2, 4, 8), and after 9 appends `(size, capacity, copies)` is `(9, 16, 15)`—matching `1 + 2 + 4 + 8 = 15 < 2 * 9`.

## Experiment 3: Cost of `insert(0, x)` vs. `append(x)`

```python
>>> a = [1, 2, 3, 4]
>>> a.insert(0, 99)   # shifts all 4 existing elements right
>>> a
[99, 1, 2, 3, 4]
>>> a.append(77)      # writes at the end in amortized O(1)
>>> a
[99, 1, 2, 3, 4, 77]
```

## Edge-case checks

Run these checks in your REPL to confirm boundary behavior:

```python
>>> # 1. Single-column grid (cols = 1): flat index equals row
>>> cols = 1
>>> [r * cols + 0 for r in range(4)]
[0, 1, 2, 3]
>>> # 2. Single-row grid (rows = 1): flat index equals col
>>> cols = 5
>>> [0 * cols + c for c in range(5)]
[0, 1, 2, 3, 4]
>>> # 3. Appending 0 items or 1 item needs 0 resizes when starting at capacity 1
>>> cap, copies = 1, 0
>>> for n in (0, 1, 2, 8, 9):
...     c, k = 1, 0
...     while c < n:
...         k += c
...         c *= 2
...     print(f"n={n}: capacity={c}, copies={k}")
...
n=0: capacity=1, copies=0
n=1: capacity=1, copies=0
n=2: capacity=2, copies=1
n=8: capacity=8, copies=7
n=9: capacity=16, copies=15
```

- Notice that at `n = 8`, capacity `8` fits all 8 items with `7` copies (`< 2 * 8`). The 9th append triggers the `8 -> 16` copy, jumping total copies to `15`.

## セルフチェック（日本語）

- [ ] 行優先順（row-major order）の式 `row * cols + col` を使い、2次元座標と1次元配列の添字を変換できる。
- [ ] `size`（使用中の要素数）と `capacity`（確保済みスロット数）の違いを区別できる。
- [ ] 容量を2倍にする動的配列で、9要素追加したときの再確保回数（4回）と総コピー数（`1 + 2 + 4 + 8 = 15`）を説明できる。
- [ ] 1回のリサイズが O(n) かかっても、n回の `append` 全体の合計コピー数が `2n` 未満になるため償却 O(1) になる理由を説明できる。
