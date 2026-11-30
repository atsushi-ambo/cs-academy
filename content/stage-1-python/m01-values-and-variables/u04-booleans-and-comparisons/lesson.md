# Booleans and comparisons

Monitoring rules combine several checks. Read each check before you combine them.

```text
latency exists? -- yes --> 0 <= latency < limit?
        |
       no
        v
      False
```

A missing reading takes the lower path. Only an existing number reaches the range check.

## Example

```python
latency = None
print(latency is not None and 0 <= latency < 50)
```

Expect `False`. The range check is skipped.

## Common mistakes

- `or` returns a chosen operand. A fallback with `or` can overwrite a valid zero.
- A chain needs both comparisons to pass. Decide which endpoints to include.
- Use `==` to compare values. Use `is` when you care about the object itself.

## At work

Use parentheses to group alert reasons. Apply the maintenance check to the whole group.

## Takeaway

Pick the right comparison, trace what Python skips, and check which value the expression returns.

## Model answer

If latency is None, the first check is False and Python skips the range. Zero is present, so Python checks the range. The lower bound includes zero.
