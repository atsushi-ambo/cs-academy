# Solutions and Explanations

## 1. `add_item`

```python
def add_item(item: str, bucket: list[str] | None = None) -> list[str]:
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket
```

- Using `None` as a sentinel prevents separate calls from sharing one mutable default list.
- When callers do pass an explicit list, `add_item` appends to that list and returns it.

## 2. `apply_pipeline`

```python
def apply_pipeline(values: list[str], transform: Callable[[str], str]) -> list[str]:
    return [transform(value) for value in values]
```

- Accepting `Callable[[str], str]` documents that any single-argument string transformer works cleanly.
- Returning a new list comprehension leaves `values` unchanged.

## 3. `parse_health_args`

```python
def parse_health_args(argv: list[str]) -> dict[str, object]:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--host", required=True)
    parser.add_argument("--port", type=int, default=443)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)
    return {"host": args.host, "port": args.port, "verbose": args.verbose}
```

- Passing `argv` directly to `parser.parse_args(argv)` keeps parsing pure and straightforward to unit test.
- `type=int` converts `--port` to an integer and `action="store_true"` turns `--verbose` into a boolean flag.
