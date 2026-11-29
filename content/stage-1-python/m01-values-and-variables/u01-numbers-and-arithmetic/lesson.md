# Numbers and arithmetic

A memory counter gives bytes. Use arithmetic to turn it into a number a teammate can read.

```text
bytes from A --+
               +-- total bytes -- / 2**20 -- MiB
bytes from B --+
```

Add both byte counts. Divide the total by the number of bytes in one MiB.

## Example

```python
total = 1048576 + 524288
print(total / (2 ** 20))
```

Expect `1.5`.

## Common mistakes

- `//` rounds down. For negative results this can differ from `int()`, which moves toward zero.
- Use `%` for the remainder. `divmod` returns the quotient first.
- The minus in `-3 ** 2` applies after the power. Use `(-3) ** 2` to group the base.
- `round` chooses the even result at exact ties. Floats can hold approximate fractions.

## At work

Use integer division to locate a file block. Use true division to show the same file's size in MiB.

## Takeaway

Decide what each result means before choosing an operator. For a display total, round after adding.

## Model answer

The floor quotient is -1, so the block begins at offset -8. Offset -1 is seven bytes from that start, so the remainder is 7.
