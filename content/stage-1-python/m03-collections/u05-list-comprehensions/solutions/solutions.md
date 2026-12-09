# Solutions and Explanations

## 1. `clean_hostnames`

```python
def clean_hostnames(names):
    return [name.strip().lower() for name in names if name.strip()]
```

- `if name.strip()` skips empty strings and whitespace-only strings.
- `name.strip().lower()` normalizes each kept hostname into a new list.

## 2. `label_latencies`

```python
def label_latencies(times_ms, limit_ms):
    return ["slow" if ms > limit_ms else "ok" for ms in times_ms]
```

- Because every input latency needs a label, the `if ... else` conditional
  expression goes before `for`.
- Strict `>` ensures a latency equal to `limit_ms` is labeled `'ok'`.

## 3. `flatten_even`

```python
def flatten_even(matrix):
    return [n for row in matrix for n in row if n % 2 == 0]
```

- `for row in matrix` is the outer loop and `for n in row` is the inner loop,
  preserving row-by-row order while `if n % 2 == 0` keeps only even integers.
