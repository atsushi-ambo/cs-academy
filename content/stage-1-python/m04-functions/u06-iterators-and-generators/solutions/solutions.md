# Solutions and Explanations

## 1. `even_values`

```python
def even_values(nums):
    for n in nums:
        if n % 2 == 0:
            yield n
```

- Using `yield` turns `even_values` into a generator function that emits one even number at a time.
- It works on any iterable, including other generators.

## 2. `stream_errors`

```python
def stream_errors(lines, keyword="ERROR"):
    for line in lines:
        if keyword in line:
            yield line.strip()
```

- Checking `keyword in line` before calling `strip()` avoids extra string allocation for non-matching lines.
- Yielding keeps memory usage `O(1)` regardless of total log size.

## 3. `take_window`

```python
def take_window(iterable, start, count):
    from itertools import islice

    if count <= 0:
        return []
    return list(islice(iterable, start, start + count))
```

- `islice(iterable, start, start + count)` advances lazily and stops immediately after reading `count` items.
- Handling `count <= 0` up front returns `[]` cleanly.
