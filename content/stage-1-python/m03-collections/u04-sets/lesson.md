# Sets

> Reference sheet. In the app you learn this unit step by step (`steps.yaml`).
> Use this page to review everything on one page.

## Unique membership and `set()` vs `{}`

A **set** holds unique, hashable items with no guaranteed order:

```python
tags = {"web", "db", "web"}  # {"web", "db"}
empty_set = set()            # NOT {} — {} is an empty dict!
```

Membership testing (`"db" in tags`) runs in **O(1)** average time, making sets
far faster than lists for repeated lookups.

## Adding and removing items

```python
s = {"a", "b"}
s.add("c")
s.discard("z")   # safe if missing
s.remove("a")    # raises KeyError if missing
```

## Set algebra

| Expression | Meaning |
|---|---|
| `a \| b` | **Union**: items in `a`, `b`, or both |
| `a & b` | **Intersection**: items in both `a` and `b` |
| `a - b` | **Difference**: items in `a` that are not in `b` |
| `a <= b` | **Subset**: `True` if every item of `a` is in `b` |

## Deduplicating while preserving order

```python
seen = set()
result = []
for item in items:
    if item not in seen:
        seen.add(item)
        result.append(item)
```

## Comparing inventories

```python
missing = sorted(expected - actual)
extra = sorted(actual - expected)
```
