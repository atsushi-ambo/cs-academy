# List comprehensions

> Reference sheet. In the app you learn this unit step by step (`steps.yaml`).
> Use this page to review everything on one page.

## Transform: `[expr for x in xs]`

```python
nums = [1, 2, 3, 4]
doubled = [n * 2 for n in nums]   # [2, 4, 6, 8]
```

A list comprehension always returns a **new** list and leaves the original
iterable unchanged.

## Filter: `[expr for x in xs if cond]`

```python
even_tens = [n * 10 for n in nums if n % 2 == 0]   # [20, 40]
```

## Conditional expression: `[a if cond else b for x in xs]`

When you want **every** item mapped to one of two values, place `if ... else`
**before** `for`:

```python
labels = ["slow" if t > 500 else "ok" for t in [120, 800, 300]]
# ["ok", "slow", "ok"]
```

## Flattening nested lists

Multiple `for` clauses run in the same outer-to-inner order as nested loops:

```python
grid = [[1, 2], [3], [4, 5]]
flat = [n for row in grid for n in row]   # [1, 2, 3, 4, 5]
```

## When a plain `for` loop is clearer

Use a normal `for` loop instead of a comprehension when:
- You are performing side effects (printing, logging, mutating another object).
- The body needs multiple steps or complex branching.
- Nesting goes deeper than two levels and harms **readability**.
