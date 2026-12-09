# Solutions and Explanations

## 1. `min_max_pair`

```python
def min_max_pair(values):
    if not values:
        raise ValueError("values must not be empty")
    return (min(values), max(values))
```

- Check `if not values:` first so empty inputs raise `ValueError` with a clear
  message.
- Returning `(min(values), max(values))` packs two computed results into a
  single immutable tuple without modifying `values`.

## 2. `head_and_rest`

```python
def head_and_rest(items):
    if not items:
        raise ValueError("items must not be empty")
    first, *rest = items
    return (first, rest)
```

- `first, *rest = items` unpacks the first item into `first` and collects all
  remaining items into a new list `rest` (even when `items` has only one
  element, where `rest` is `[]`).

## 3. `build_port_map`

```python
def build_port_map(endpoints):
    port_map = {}
    for host, port, service in endpoints:
        port_map[(host, port)] = service
    return port_map
```

- Unpacking `host, port, service` directly in the `for` header makes the loop
  readable without magic indexes like `item[0]` or `item[2]`.
- Because `(host, port)` is a tuple of immutable values, it is hashable and can
  be used directly as a dictionary key.
