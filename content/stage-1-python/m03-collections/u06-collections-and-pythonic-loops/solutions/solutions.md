# Solutions and Explanations

## 1. `top_n_tags`

```python
def top_n_tags(tags, n):
    from collections import Counter

    if n <= 0:
        return []
    counts = Counter(tags)
    ranked = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    return [tag for tag, _ in ranked[:n]]
```

- `Counter(tags)` counts occurrences in a single linear pass.
- Sorting by `(-pair[1], pair[0])` orders highest count first and breaks ties alphabetically.

## 2. `group_ports_by_host`

```python
def group_ports_by_host(entries):
    from collections import defaultdict

    groups = defaultdict(list)
    for host, port in entries:
        groups[host].append(port)
    return dict(groups)
```

- `defaultdict(list)` initializes missing host keys with a fresh empty list on first access.
- Returning `dict(groups)` gives callers a plain dictionary that raises `KeyError` on unexpected lookups.

## 3. `rolling_last`

```python
def rolling_last(items, size):
    from collections import deque

    if size <= 0:
        return []
    return list(deque(items, maxlen=size))
```

- `deque(items, maxlen=size)` keeps only the most recent `size` items in constant extra memory per slot.
- Returning `[]` early handles zero or negative window sizes cleanly.
