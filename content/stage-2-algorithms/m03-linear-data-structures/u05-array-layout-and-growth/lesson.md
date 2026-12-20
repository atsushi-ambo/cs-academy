# Fixed, multidimensional, and dynamic arrays (amortized growth)

A **fixed array** stores equal-size slots **contiguous** in memory, giving `O(1)` index access via offset arithmetic (`start + i * width`).

## Mental model

In **row-major order**, a 2D grid packs rows end-to-end in one flat array: `index = row * cols + col` (for 3 columns, `(1, 2)` is `1 * 3 + 2 = 5`). Python lists of lists instead hold references to separate rows.

A **dynamic array** tracks `size` (used slots) and `capacity` (total slots). When `size == capacity`, it allocates `2 * capacity` slots, copies all `size` items, and writes the new value.

```text
Doubling growth from capacity 1:
  cap 1: [A]                 (0 copies)
  cap 2: [A][B]              (+1 copy)
  cap 4: [A][B][C][D]        (+2 copies)
  cap 8: [A][B][C][D][E]...  (+4 copies)  -> total 1+2+4 = 7 < 2n
```

| Operation | Fixed / Dynamic Array | Notes |
|---|---|---|
| Read/write `[i]` or `[r * cols + c]` | `O(1)` | Direct offset calculation |
| `append(x)` (room left) | `O(1)` | Write at `slots[size]` |
| `append(x)` (resize) | `O(n)` single call | Allocate `2n`, copy `n` |
| `append(x)` over `n` pushes | **Amortized `O(1)`** | Total copies `< 2n` |
| `insert(0, x)` / `x in arr` | `O(n)` | Shifts or scans slots |

## Worked trace: 9 appends from `capacity = 1`

1. `value=0`: fits (`size=1, cap=1, copies=0`).
2. `value=1`: full → double to `cap=2` (`copies=1`, `size=2`).
3. `value=2`: full → double to `cap=4` (`copies=3`, `size=3`). `value=3` fits (`size=4`).
4. `value=4`: full → double to `cap=8` (`copies=7`). `5..7` fit (`size=8`).
5. `value=8`: full → double to `cap=16` (`copies=15`, `size=9`). Total copies: `1+2+4+8 = 15 < 18`.

## Common mistakes & edge cases

- **Confusing `size` and `capacity`**: free slots count toward `capacity`, not `size`.
- **Growing by `+1` instead of `* 2`**: copying on every append makes `n` pushes `O(n^2)`.
- **CPython lists**: Python over-allocates for amortized `O(1)` `append`, using its own growth schedule (~1.125×).

## Interview pattern takeaway

Flattening 2D grids (`r * cols + c`) simplifies matrix problems, and understanding amortized doubling explains why `append` is fast while repeated `insert(0, x)` is `O(n^2)`.

## ポイント要約（日本語）

- **固定長配列**は連続メモリにより `O(1)` でアクセスでき、2次元配列は `row * cols + col`（行優先順）で1次元化できます。
- **動的配列**は満杯時に容量を2倍へ拡張します。1回の拡張は `O(n)` でも、`n` 回の総コピー数は `2n` 未満になるため**償却 `O(1)`** です。
- 先頭挿入 `insert(0, x)` や値検索は要素の移動・走査で `O(n)` かかります。
