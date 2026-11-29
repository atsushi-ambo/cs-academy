# Variables, types, and None

A log can hold a number as text. Convert it before doing arithmetic. Keep a missing field separate.

```text
raw -------> "7"  (str)
saved -----/
              int(raw)
                  |
count --------->  7   (int)
```

The first two names refer to the same text. Converting the text gives an integer for count.

## Example

```python
raw = "7"
saved = raw
count = int(raw)
raw = None
print(saved, count + 1, raw is None)
```

Expect `7 8 True`.

## Common mistakes

- Calling `int(raw)` leaves the original name unchanged. Save the result to reuse it.
- `int("1.5")` raises ValueError. Use `float` for text with a fractional part.
- Use `is None` for absence. Zero is a valid reading and empty text is still a string.

## At work

A missing sample can mean the collector was offline. A zero can mean the server had nothing to do.

## Takeaway

Check the type when the result surprises you. Choose when to convert and how to represent absence.

## Model answer

None means there was no reading. Zero means the count was measured and was zero. An empty string means the text field has no characters. I use is None to detect a missing reading.
