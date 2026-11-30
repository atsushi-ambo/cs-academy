# Strings

Log text often has a fixed layout. Split it so your code can work with individual fields.

```text
WARN|cache|slow|west
    ^     ^
    cut   cut
```

The two arrows mark the cuts. The remaining part is the whole message, including its pipe.

## Example

```python
fields = " WARN | cache | slow | west ".split("|", 2)
print(f"{fields[1].strip()}: {fields[2].strip()}")
```

Expect `cache: slow | west`.

## Common mistakes

- Slices stop before the stop index. A single index can raise an error past the end.
- String methods return values. Save or use the result of `replace` or `strip`.
- `strip` trims the ends. `split(" ")` can keep empty fields between spaces.

## At work

Save the raw line for an incident review. Use trimmed fields for a report.

## Takeaway

Follow the shape of the input. Limit splits when later separators are part of the message.

## Model answer

I split on the pipe at most twice. The third field keeps any pipe inside the message. I use strip to remove whitespace from the edges of that field.
