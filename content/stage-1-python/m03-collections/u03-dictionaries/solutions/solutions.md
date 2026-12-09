# Solutions and Explanations

## 1. `count_words`

```python
def count_words(words):
    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1
    return counts
```

- `counts.get(word, 0)` returns `0` the first time a word appears and the
  existing count on every subsequent occurrence.

## 2. `invert_unique`

```python
def invert_unique(mapping):
    inverted = {}
    for key, value in mapping.items():
        if value in inverted:
            raise ValueError(f"Duplicate value: {value}")
        inverted[value] = key
    return inverted
```

- Checking `if value in inverted:` before assigning catches duplicate values
  instead of silently overwriting an earlier key.

## 3. `group_by_role`

```python
def group_by_role(servers):
    groups = {}
    for host, role in servers:
        if role not in groups:
            groups[role] = []
        groups[role].append(host)
    return groups
```

- Each new role initializes an empty list once, and `append` preserves the
  original encounter order of hosts without mutating the input list.
