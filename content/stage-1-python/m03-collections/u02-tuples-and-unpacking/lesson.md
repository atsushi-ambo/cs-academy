# Tuples and unpacking

> Reference sheet. In the app you learn this unit step by step (`steps.yaml`).
> Use this page to review everything on one page.

## What is a tuple?

A **tuple** is an ordered collection of values, like a list, except it is
**immutable**: after you create a tuple, you cannot change its items, append to
it, or remove from it.

```python
endpoint = ("web01", 443)
endpoint[0]   # "web01"
endpoint[-1]  # 443
len(endpoint) # 2
```

Trying to assign to an index raises `TypeError`:

```python
endpoint[1] = 80
# TypeError: 'tuple' object does not support item assignment
```

## When to use a tuple vs. a list

- Use a **list** when you have a collection of similar items that may grow,
  shrink, or be reordered (e.g., `servers = ["web01", "web02"]`).
- Use a **tuple** for a **fixed record** where each position has a specific
  meaning (e.g., `(host, port)`, `(latitude, longitude)`, `(year, month, day)`).

## Single-element tuple syntax

Parentheses alone group expressions like `(2 + 3)`. To make a 1-element tuple,
you **must** include a **trailing comma**:

```python
not_tuple = ("web01")   # str
one_item  = ("web01",)  # tuple of length 1
empty     = ()          # tuple of length 0
```

## Packing, unpacking, and swapping

Creating a tuple from comma-separated values is called **packing**. Assigning
its items to separate variables is called **unpacking**:

```python
record = "db01", 5432        # packing
host, port = record          # unpacking
```

Because Python evaluates the right side completely before assigning to the left
side, you can **swap** two variables in one line:

```python
primary, backup = "db01", "db02"
primary, backup = backup, primary
# primary == "db02", backup == "db01"
```

## Star unpacking

Prefix one variable with `*` to collect zero or more remaining items into a
**list**:

```python
first, *middle, last = [10, 20, 30, 40]
# first == 10, middle == [20, 30], last == 40

head, *rest = ["only"]
# head == "only", rest == []
```

## Returning multiple values

Functions often return a tuple so the caller can unpack the result directly:

```python
def min_max(values):
    return min(values), max(values)

low, high = min_max([8, 3, 12, 5])
```

## Tuples as dictionary keys

Dictionary keys must be **hashable** (their value cannot change after creation).
Lists are mutable so they cannot be dictionary keys, but tuples of immutable
values (strings, ints, floats, tuples) **can** be keys:

```python
port_map = {
    ("web01", 80): "http",
    ("web01", 443): "https",
}
print(port_map[("web01", 443)])  # "https"
```

## Summary

- Tuples are ordered and **immutable** (`(a, b)`).
- A 1-item tuple requires a trailing comma: `(x,)`.
- Unpacking assigns positions to names (`host, port = endpoint`) and swaps cleanly (`a, b = b, a`).
- Star unpacking (`first, *rest = items`) always collects the starred items into a `list`.
- Tuples of immutable values are **hashable** and work as dictionary keys.
