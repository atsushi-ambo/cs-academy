# for loops and range

## Why & mental model

To check every server or sum an invoice, repeat an indented block over a sequence. `for host in hosts` pulls one value at a time. When you need numeric positions or a fixed repeat count, `range(start, stop, step)` generates integers lazily starting at `start` and stopping **before** `stop` (**exclusive stop**).

## Diagram and loop forms

```text
hosts:   "web"   "db"   "cache"
index:     0       1       2      <- len(hosts) == 3, last index is 2
```

| Form | Yields | Best use | Example |
| --- | --- | --- | --- |
| `for x in seq` | Each item | Reading values cleanly | `ping(host)` |
| `for i in range(len(seq))` | Index `0..n-1` | Index arithmetic (`i - 1`, parallel lists) | `hosts[i]` |
| `for i, x in enumerate(seq)` | `(index, item)` | Need both index and value | `f"{i}: {host}"` |
| `range(start, stop, step)` | Stepped ints | Custom steps or countdowns | `range(3, -1, -1)` |

## Worked step-by-step trace

Trace an accumulator (`total = 0`) over `prices = [120, 80, 50]` and check `range(2, 6, 2)`:

```python
total = 0
for price in [120, 80, 50]:
    total += price
print(total)                 # 250
print(list(range(2, 6, 2)))  # [2, 4]
```

| Iteration | `price` | `total` before | `total` after |
| --- | --- | --- | --- |
| Start | — | `0` | `0` |
| 1 | `120` | `0` | `120` |
| 2 | `80` | `120` | `200` |
| 3 | `50` | `200` | `250` |

To collect all transformed values instead of one total, initialize `results = []` before the loop and call `results.append(...)` inside.

## Common mistakes & edge cases

- **Exclusive `stop` off-by-one**: `range(2, 6, 2)` produces `[2, 4]`, never `6`. For `3, 2, 1, 0`, use `range(3, -1, -1)` (`range(3, 0, -1)` stops at `1`).
- **Wrong `step` sign**: `range(3, 0)` defaults to `step=+1` and yields `[]`.
- **Resetting inside the loop**: putting `total = 0` inside the `for` body erases prior iterations.
- **Empty list `[]`**: the loop runs `0` times and `total` safely remains `0`.

## Practical & interview takeaway

Prefer `for x in seq` or `enumerate(seq)` unless you need explicit index math. In interviews, a single `for` pass keeping a scalar accumulator runs in **O(n)** time and **O(1)** extra space; appending to a list takes **O(n)** extra space.

## ポイント要約（日本語）

- `for` は要素を順に取り出し、`range(start, stop, step)` は `stop` を**含まない**整数列を作る。
- 集計用の変数（`total = 0` や `results = []`）はループの**外**で初期化し、ループ内で更新する。
- インデックスと値の両方がほしい場合は `enumerate()` を使うと読みやすい。
