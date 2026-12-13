# Solutions and Explanations

## 1. `build_url`

```python
def build_url(host, port=443, scheme="https", path="/"):
    if not path.startswith("/"):
        path = "/" + path
    return f"{scheme}://{host}:{port}{path}"
```

- Giving `port`, `scheme`, and `path` default values lets callers pass only
  `host` for the common HTTPS case and override individual parts by keyword.
- Normalizing `path` ensures `"health"` and `"/health"` both produce `"/health"`.

## 2. `add_header`

```python
def add_header(name, value, headers=None):
    result = {} if headers is None else dict(headers)
    result[name] = value
    return result
```

- Using `headers=None` avoids the shared mutable default bug.
- Copying `dict(headers)` ensures the caller's original dictionary is never
  mutated.

## 3. `merge_config`

```python
def merge_config(base, **overrides):
    merged = dict(base)
    merged.update(overrides)
    return merged
```

- `**overrides` collects any number of keyword arguments into a dictionary.
- Copying `base` first keeps the original defaults intact while applying every
  override.
