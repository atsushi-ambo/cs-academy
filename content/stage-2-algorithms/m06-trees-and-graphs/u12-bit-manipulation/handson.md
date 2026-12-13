# Hands-on

Save this script as `bits_demo.py` in a scratch directory and run `python3 bits_demo.py`.

```python
n = 29
temp, bits = n, 0
while temp:
    temp &= temp - 1
    bits += 1

items = [2, 4, 6]
subsets = [
    [items[i] for i in range(len(items)) if (mask >> i) & 1]
    for mask in range(1 << len(items))
]
print(bits, len(subsets), subsets[-1])
```

Expected output

```text
4 8 [2, 4, 6]
```

Change `n` to `64` and verify `bits == 1` because `64` is a power of two.
