# Regular expressions (basics)

> Reference sheet. In the app you learn this unit step by step (`steps.yaml`).
> Use this page to review everything on one page.

## Raw strings (`r"..."`)

Always prefix regex patterns with `r` so Python does not interpret `\d`, `\b`,
or `\.` as normal string escapes:

```python
import re
pattern = r"\d+\.\d+"
```

## Core functions in `re`

| Function | Behavior |
| --- | --- |
| `re.search(pat, s)` | Find the first match **anywhere** in `s` (returns `Match` or `None`) |
| `re.match(pat, s)` | Match only at the **start** of `s` |
| `re.fullmatch(pat, s)` | Require the **entire** string `s` to match `pat` |
| `re.findall(pat, s)` | Return a list of all non-overlapping matches |
| `re.sub(pat, repl, s)` | Return a new string with every match replaced by `repl` |

## Common building blocks

- Character classes: `\d` (digit), `\w` (word char), `\s` (whitespace), `\S` (non-whitespace), `[a-z0-9-]` (custom set)
- Wildcard and escaping: `.` matches any character except newline; `\.` matches a literal dot
- Quantifiers: `+` (1+), `*` (0+), `?` (0 or 1), `{n}`, `{n,m}`
- Anchors: `^` (start), `$` (end), `\b` (word boundary)
- Capturing groups: `(...)` lets you extract pieces with `m.group(1)` or `m.groups()`

```python
m = re.fullmatch(r"([A-Z]+) (/\S*) HTTP/(\d+\.\d+)", "GET /health HTTP/1.1")
if m:
    method, path, version = m.groups()
```

## Summary

- Use `r"..."` for all regex patterns.
- Use `re.fullmatch` for validation and `re.search` / `re.findall` for extraction.
- Escape literal dots (`\.`) and use capturing groups `(...)` to pull out fields.
