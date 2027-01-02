# Solutions for Your Very First Python Program

## `format_greeting`

Use an f-string to plug `name` and `role` directly into the exact sentence template:

```python
def format_greeting(name, role):
    return f"Hello, {name}! Welcome to CS Academy ({role})."
```

This avoids clunky `+` concatenation and makes every space, comma, parenthesis, and period easy to inspect at a glance.

## `add_text_numbers`

Because text from `input()` arrives as `str`, strip surrounding whitespace first and convert each string to `int` before adding:

```python
def add_text_numbers(a_text, b_text):
    return int(a_text.strip()) + int(b_text.strip())
```

Without `int()`, `+` would concatenate the strings instead of adding their numeric values.

## `receipt_line`

An f-string can compute expressions directly inside `{...}` and automatically format integers as text:

```python
def receipt_line(item, price, qty):
    return f"{item} x{qty} = {price * qty} JPY"
```

Computing `price * qty` inside the placeholder avoids a `TypeError` and keeps the formatting line concise.
