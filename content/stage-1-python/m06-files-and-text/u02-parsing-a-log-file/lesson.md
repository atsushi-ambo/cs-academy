# Parsing a log file

> Reference sheet. In the app you learn this unit step by step (`steps.yaml`).
> Use this page to review everything on one page.

## Common log line pattern

Many server and application logs follow a line-per-event format:

```text
[ERROR] api01: upstream 10.0.0.5:8080 timed out
```

## Cleaning and skipping noise

Always call `.strip()` first and ignore blank lines or comments:

```python
line = raw.strip()
if not line or line.startswith("#"):
    continue
```

## `split(maxsplit=1)` vs `split()`

Plain `split()` breaks the entire message into words. Use `maxsplit=1` to peel
off just the first field:

```python
tag, rest = line.split(maxsplit=1)
level = tag.strip("[]").upper()
```

## `partition()` for safe splitting

`rest.partition(":")` always returns `(before, sep, after)` and splits on the
**first** `:` only:

```python
host, sep, message = rest.partition(":")
if not sep:
    # malformed line — skip safely
    continue
```

Because it stops at the first `:`, timestamps (`10:15:00`) and `host:port`
values inside the message remain untouched.

## Streaming and aggregating

Iterate over a file object directly (`for raw in f:`) instead of reading the
entire file into memory with `.read()`. Tally counts in a dictionary:

```python
counts = {}
counts[level] = counts.get(level, 0) + 1
```

## Summary

- Strip whitespace and skip blank/comment lines before parsing.
- Prefer `split(maxsplit=1)` and `partition()` over bare `split()`.
- Handle malformed lines gracefully (`return None` or `continue`) so one bad
  line never crashes an entire log report.
