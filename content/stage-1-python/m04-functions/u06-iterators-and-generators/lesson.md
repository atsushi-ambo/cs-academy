# Iterators, generators, and lazy pipelines

> Reference sheet. Learn step by step in `steps.yaml`.

## Iterator Protocol: `iter`, `next`, `StopIteration`

An **iterable** (like `list` or `str`) produces an **iterator** via `iter()`. `next(it)` yields one item at a time until `StopIteration` (or returns the optional default):

```python
it = iter(["alpha", "beta"])
next(it)          # "alpha"
next(it)          # "beta"
next(it, "done")  # "done"
```

## Generators (`yield`) and Expressions

Functions containing `yield` return a generator without executing their body. Each `next()` resumes where it paused:

```python
def count_up(limit):
    n = 1
    while n <= limit:
        yield n
        n += 1

squares = (n * n for n in count_up(5))  # lazy
```

Generators are **single-pass**: once exhausted, iterating again yields nothing.

## Streaming Pipelines in `O(1)` Memory

```text
Eager (lists):  file -> [all lines] -> [stripped] -> [errors]  O(n)
Lazy (gens):    file -> strip(line) -> keep ERROR -> next()    O(1)
```

| Feature | List `[...]` | Generator `(...)` |
| --- | --- | --- |
| Evaluation | Eager | Lazy (on demand) |
| Extra memory | `O(n)` | `O(1)` |
| Reusable? | Yes | No (single-pass) |

## Slicing Lazy Streams with `itertools.islice`

Generators do not support `g[1:4]`. Use `itertools.islice(g, start, stop)`:

```python
from itertools import islice

def errors(lines):
    for line in lines:
        if "ERROR" in line:
            yield line.strip()

first_two = list(islice(errors(log_lines), 2))
```

## Worked Trace

```python
def gen():
    print("A")
    yield 1
    print("B")
    yield 2

g = gen()   # prints nothing yet
next(g)     # prints "A", returns 1
next(g)     # prints "B", returns 2
```

## Common Mistakes

- Calling `list(g)` twice and expecting the second call to repeat items.
- Writing `return x` in a loop instead of `yield x`.
- Slicing directly (`g[:3]` raises `TypeError`); use `islice(g, 3)`.

## ポイント要約（日本語）

- `iter(xs)` でイテレータを作り、`next(it)` で1件ずつ取り出す。終了時は `StopIteration`（第2引数で既定値指定可）。
- `yield` 関数は値を返すたびに一時停止し、**1回走査すると空になる（single-pass）**。
- ジェネレータ式 `(...)` の連結で巨大ログを `O(1)` メモリ処理でき、`islice` で必要件数だけ切り出せる。
