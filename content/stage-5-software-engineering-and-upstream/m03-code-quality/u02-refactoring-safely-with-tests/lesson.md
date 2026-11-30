# Refactoring safely with tests

## Why
A small rewrite can change who gets woken up. Record the paging rule before you simplify it.

## Diagram
```text
old code ----> same test cases <---- refactored code
```
The old and new versions each run the same cases.

## Example
```python
def page_required(minutes, acknowledged):
    return minutes >= 5 and not acknowledged

print(page_required(5, False), page_required(5, True))
```
Expect `True False`. Minute five qualifies only if nobody has taken charge.

## Common mistakes
A single test with minutes set to ten misses a cutoff error at five. Check the exact edge.
Returning a set would remove repeated names. Keep duplicates if callers expect them.

## Real-world use
Capture edge cases before extracting a helper from a paging rule.

## Summary
Record behavior, make one small change, and rerun the same tests.
