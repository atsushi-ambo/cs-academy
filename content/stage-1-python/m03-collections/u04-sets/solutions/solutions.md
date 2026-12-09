# Solutions and Explanations

## 1. `unique_count`

```python
def unique_count(items):
    return len(set(items))
```

- Converting `items` to a `set` automatically collapses duplicates, and `len()`
  counts the remaining unique elements without mutating `items`.

## 2. `inventory_diff`

```python
def inventory_diff(expected, actual):
    expected_set = set(expected)
    actual_set = set(actual)
    return {
        "missing": sorted(expected_set - actual_set),
        "extra": sorted(actual_set - expected_set),
    }
```

- Set difference is directional: `expected_set - actual_set` gives items that
  should be running but are not, while `actual_set - expected_set` gives
  unexpected items. Sorting produces deterministic lists.

## 3. `deduplicate_keep_order`

```python
def deduplicate_keep_order(items):
    seen = set()
    result = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result
```

- Because `item not in seen` is O(1) on a set, this runs in O(n) total time
  while preserving the first occurrence order in `result`.
