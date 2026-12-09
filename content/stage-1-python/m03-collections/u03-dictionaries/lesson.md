# Dictionaries

> Reference sheet. In the app you learn this unit step by step (`steps.yaml`).
> Use this page to review everything on one page.

## Key-value lookup

A **dictionary** (`dict`) stores **key-value pairs** so you can look up values
by key instead of by numeric index:

```python
ports = {"http": 80, "https": 443, "ssh": 22}
ports["https"]        # 443
ports.get("dns", 53)  # 53 (safe default when key is missing)
```

Using `ports["dns"]` raises `KeyError` when the key is missing. Using
`ports.get("dns", 53)` returns the default `53` without changing `ports`.

## Updating and deleting keys

```python
counts = {"ok": 3, "err": 1}
counts["ok"] = 5              # overwrite existing key
counts["warn"] = 2            # add new key
err_count = counts.pop("err") # remove and return value (1)
del counts["warn"]            # remove without returning
```

## Membership and iteration

`key in d` checks whether `key` is one of the dictionary's **keys** (not values).

```python
for key in ports:                 # keys
    ...
for val in ports.values():        # values
    ...
for key, val in ports.items():    # (key, value) pairs
    ...
```

## Frequency counting pattern

```python
counts = {}
for item in items:
    counts[item] = counts.get(item, 0) + 1
```

## Grouping pattern

```python
groups = {}
for host, role in servers:
    if role not in groups:
        groups[role] = []
    groups[role].append(host)
```

## Avoid mutating inputs

When merging or transforming dictionaries in a function, start from a new
dictionary (`result = defaults.copy()`) instead of modifying a caller's dict in
place.
