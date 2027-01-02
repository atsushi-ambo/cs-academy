# Solutions for Think Like a Programmer

## `sum_inclusive`

Handle the reversed-range edge case first, then loop through `range(start, stop + 1)` so `stop` is included:

```python
def sum_inclusive(start, stop):
    if start > stop:
        return 0
    total = 0
    for n in range(start, stop + 1):
        total += n
    return total
```

Keep `return total` unindented to match `for` so the loop finishes before returning.

## `clean_positive_scores`

Create a brand-new list and append only valid scores in the closed interval `0 <= s <= 100`:

```python
def clean_positive_scores(scores):
    cleaned = []
    for s in scores:
        if 0 <= s <= 100:
            cleaned.append(s)
    return cleaned
```

This preserves the caller's original list and avoids the classic bug of removing elements while iterating.

## `password_strength`

Decompose the rules into two clear phases: check length first, then scan characters once to track letter and digit flags:

```python
def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_letter = False
    has_digit = False
    for ch in pw:
        if ch.isalpha():
            has_letter = True
        if ch.isdigit():
            has_digit = True
    if has_letter and has_digit:
        return "strong"
    return "medium"
```

Punctuation alone satisfies neither `isalpha()` nor `isdigit()`, so an 8-character string of only symbols or only letters returns `"medium"`.
