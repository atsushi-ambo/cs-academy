# How memory holds data: addresses, references, stack and heap

A memory **address** is a location in memory. A Python name holds a **reference** (an arrow) pointing to an object on the **heap**.

## Mental model

- **Call stack**: holds active **frames** (local names and return points).
- **Heap**: holds objects (`list`, `dict`, `bytearray`). A returned object outlives the call frame that created it.

```text
names in a frame          heap objects
queue ──────────────────> list ["open"]
alias ────────────────────^
copy  ──────────────────> another list ["open"]
```

| Check / Tool | What it does | Copy behavior |
|---|---|---|
| `a is b` / `id(a)` | Tests same live object (identity) | None |
| `a == b` | Tests equal contents (value) | None |
| `a[:]` (1D list) | New outer list, shared item refs | Shallow copy (`O(n)`) |
| `[r[:] for r in g]` | New outer list and new inner rows | Row copy (`O(r + c)`) |
| `memoryview(data)[:k]` | Window onto same `bytearray` bytes | Zero-copy view (`O(1)`) |

## Worked trace: Shared-row trap

Run `grid = [[0] * 3] * 2`, then `grid[0][1] = 7`:
1. `[0] * 3` creates **one** row `R = [0, 0, 0]` on the heap.
2. `[R] * 2` repeats the reference to `R` twice (`grid[0] is grid[1]`).
3. `grid[0][1] = 7` mutates `R`, so `grid` becomes `[[0, 7, 0], [0, 7, 0]]`.
4. Use `[[0] * 3 for _ in range(2)]` to allocate separate rows.

## Common mistakes & edge cases

- **Shallow outer copy**: `grid[:]` creates a new outer list, but `grid[:][0] is grid[0]` remains `True`.
- **Dead `id()` comparison**: `id(obj)` is only unique while `obj` is alive; freed addresses can be reused.
- **Argument aliasing**: passing a list passes its reference—`items[0] = 8` mutates the caller's list, while `items = []` only rebinds the local name.

## Interview pattern takeaway

Backtracking and DP bugs often stem from aliasing (`[[0] * n] * m` or saving `path` instead of `path[:]`). Decide whether to share a view or copy before mutating.

## ポイント要約（日本語）

- Pythonの変数はオブジェクト自体ではなく**参照（矢印）**を持ち、実体は**ヒープ**に置かれます。
- `is` は同一オブジェクトか、`==` は値が等しいかを調べます。
- `grid[:]` や `[[0] * n] * m` は内側の行を共有するため、2次元配列は内包表記や行ごとの `row[:]` で独立させます。`memoryview` はバイト列をコピーせず共有します。
