# Default and keyword arguments

> Reference sheet. In the app you learn this unit step by step (`steps.yaml`).
> Use this page to review everything on one page.

## Default parameter values

A parameter can have a default value used whenever the caller omits it:

```python
def connect(host, port=443, timeout=5):
    return f"{host}:{port} (timeout={timeout}s)"

connect("api01")           # "api01:443 (timeout=5s)"
connect("db01", 5432)      # "db01:5432 (timeout=5s)"
```

Parameters with defaults must appear **after** parameters without defaults.

## Keyword arguments

Passing arguments by name makes call sites clear and lets you skip earlier
optional parameters:

```python
connect("api01", timeout=10)
connect(timeout=10, host="api01")
```

Rule: in any call, all positional arguments must come **before** keyword
arguments.

## The mutable default argument bug

Default expressions are evaluated **once**, when `def` runs. Using a mutable
default like `[]` or `{}` shares one object across every call that omits it:

```python
# BAD: shared list across calls
def add_tag(tag, tags=[]):
    tags.append(tag)
    return tags

# GOOD: None sentinel
def add_tag(tag, tags=None):
    if tags is None:
        tags = []
    tags.append(tag)
    return tags
```

## Keyword-only parameters

Put a bare `*` in the parameter list to require callers to name everything that
follows:

```python
def fetch(url, *, timeout=5, retries=3):
    ...

fetch("https://example.com", timeout=10)   # OK
# fetch("https://example.com", 10)         # TypeError
```

## `*args` and `**kwargs`

- `*args` packs extra positional arguments into a `tuple`.
- `**kwargs` packs extra keyword arguments into a `dict`.
- At a call site, `*seq` unpacks a sequence into positional arguments and
  `**mapping` unpacks a dict into keyword arguments.

```python
def merge_config(base, **overrides):
    merged = dict(base)
    merged.update(overrides)
    return merged
```

## Summary

- Use default values for common settings and keyword arguments for readability.
- Always use `None` instead of `[]` or `{}` as a default parameter value.
- Use `*` for keyword-only parameters, `*args` for extra positional arguments,
  and `**kwargs` for extra keyword arguments.
