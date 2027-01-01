# Standard library collections and Pythonic loops

> Reference sheet. In the app you learn this unit step by step (`steps.yaml`).
> Use this page to review everything on one page.

## Parallel Loops: `enumerate` and `zip`

Instead of indexing with `range(len(xs))`, let Python hand you the position or pair items directly:

```python
tasks = ["backup", "rotate", "verify"]
for num, task in enumerate(tasks, start=1):
    print(f"{num}: {task}")

hosts = ["web01", "api01", "db01"]
codes = [200, 503]
for host, code in zip(hosts, codes):
    print(host, code)  # stops at shortest: ("web01", 200), ("api01", 503)
```

Notice `zip` **stops when the shortest input ends** (`"db01"` is silently dropped unless you use `strict=True` or `itertools.zip_longest`).

## Condition Checks and Custom Sorting

| Built-in | Returns | Short-circuits? |
| --- | --- | --- |
| `any(xs)` | `True` if at least one item is truthy (`False` if empty) | Yes, on first truthy |
| `all(xs)` | `True` if every item is truthy (`True` if empty) | Yes, on first falsy |
| `sorted(xs, key=fn)` | New sorted list ordered by `fn(item)` | No (reads all) |

```python
pairs = [("api", 40), ("web", 120), ("auth", 40)]
ranked = sorted(pairs, key=lambda p: (-p[1], p[0]))
# [("web", 120), ("api", 40), ("auth", 40)]
```

Negating a numeric score (`-p[1]`) orders descending while keeping `p[0]` ascending as a **tie-breaker**.

## Counting and Grouping: `Counter` and `defaultdict`

```python
from collections import Counter, defaultdict

events = ["ok", "err", "ok", "timeout", "ok"]
counts = Counter(events)
counts.most_common(2)  # [("ok", 3), ("err", 1)]

groups = defaultdict(list)
for host, role in [("w1", "web"), ("d1", "db"), ("w2", "web")]:
    groups[role].append(host)
# {"web": ["w1", "w2"], "db": ["d1"]}
```

## Bounded Rolling Windows with `deque`

```text
deque(maxlen=3) after appending 1, 2, 3, 4:
append(4) --->  [ 2 | 3 | 4 ]   (1 evicted from left in O(1))
popleft() <---    2             (O(1), unlike list.pop(0) which is O(n))
```

## Common Mistakes

- Expecting `zip` to pad shorter lists with `None` (it stops at the shortest).
- Reading a missing key on a `defaultdict(int)` when you only wanted to check membership—it inserts `0`! Use `key in d` instead.
- Forgetting that `list.pop(0)` shifts every remaining element (`O(n)`); use `deque.popleft()` (`O(1)`).

## ポイント要約（日本語）

- `enumerate(xs, start=1)` で番号付きループ、`zip(a, b)` で複数シーケンスの同時走査ができる（`zip` は**短い方**で止まる）。
- `any()` は1つでも真なら `True`、`all()` はすべて真なら `True`（空のときはそれぞれ `False` / `True`）。
- `sorted(xs, key=lambda p: (-p[1], p[0]))` のようにタプルを返すと、降順と昇順の**タイブレーク**を組み合わせられる。
- `Counter` は出現回数集計、`defaultdict(list)` はグループ化に便利。ただし `defaultdict` は未登録キーを読むだけで初期値が挿入されるので存在確認は `in` を使う。
- `deque(maxlen=n)` は古い要素を自動で捨てる固定長ウィンドウで、先頭からの取り出し（`popleft`）が `O(1)`。
