# Hands-on: Trace references, shallow copies, and views

Open a Python 3 REPL (`python3`) and run each experiment line by line to see how names, objects, copies, and views behave in memory.

## Experiment 1: Alias vs. shallow copy (`is`, `==`, `id()`)

```python
>>> queue = ["open"]
>>> alias = queue
>>> copy = queue[:]
>>> alias.append("done")
>>> queue
['open', 'done']
>>> copy
['open']
>>> queue is alias, queue is copy, alias == ["open", "done"]
(True, False, True)
>>> id(queue) == id(alias), id(queue) == id(copy)
(True, False)
```

Expected takeaway: `alias = queue` binds a second name to the same list object (`is` is `True`). Slicing `queue[:]` allocates a second list (`is` is `False`), so mutating `alias` changes `queue` but not `copy`.

## Experiment 2: Nested list aliasing (`[[0] * n] * m` trap)

```python
>>> bad_grid = [[0] * 3] * 2
>>> bad_grid[0] is bad_grid[1]
True
>>> bad_grid[0][1] = 7
>>> bad_grid
[[0, 7, 0], [0, 7, 0]]
>>> good_grid = [[0] * 3 for _ in range(2)]
>>> good_grid[0] is good_grid[1]
False
>>> good_grid[0][1] = 7
>>> good_grid
[[0, 7, 0], [0, 0, 0]]
```

Expected output: `bad_grid` prints `[[0, 7, 0], [0, 7, 0]]` because `* 2` repeats the same inner list reference. `good_grid` prints `[[0, 7, 0], [0, 0, 0]]` because each iteration builds a fresh row.

## Experiment 3: `memoryview` vs. `bytearray` slice

```python
>>> data = bytearray([3, 4, 5])
>>> view = memoryview(data)
>>> cloned = data[:]
>>> view[0] = 9
>>> list(data), list(cloned)
([9, 4, 5], [3, 4, 5])
```

Expected output: `([9, 4, 5], [3, 4, 5])`. Writing through `view` mutates the underlying bytes of `data`, whereas `data[:]` creates an independent byte buffer.

## Edge-case checks

Test these boundary cases in your REPL:

```python
>>> # 1. Shallow copy of a nested list still shares inner rows
>>> outer_copy = good_grid[:]
>>> outer_copy is good_grid, outer_copy[1] is good_grid[1]
(False, True)
>>> # 2. Empty list slice still produces a distinct object
>>> empty = []
>>> empty[:] is empty
False
>>> # 3. Rebinding an alias (+=) vs. in-place list append
>>> x = [1]
>>> y = x
>>> y = y + [2]   # creates a new list and rebinds y
>>> x, y
([1], [1, 2])
```

- What happens if you run `view.release()` and then read `view[0]`? Python raises `ValueError: operation forbidden on released memoryview object`.
- Only compare `id(a) == id(b)` while both `a` and `b` are alive; Python can reuse the memory address of a garbage-collected object.

## セルフチェック（日本語）

- [ ] `is`（同一オブジェクトか）と `==`（値が等しいか）の違いを説明できる。
- [ ] `[[0] * 3] * 2` で全行が同時に書き換わる理由を、参照の矢印で説明できる。
- [ ] `grid[:]` が浅いコピー（outer list だけ新規作成・内側の行は共有）であることを確認した。
- [ ] `memoryview(data)` への書き込みが元の `bytearray` に反映され、`data[:]` は独立したコピーになることを実験で確認した。
