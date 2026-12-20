# Hands-on: Bases, permission masks, and two's complement

Work in a scratch folder outside the course repository using Python 3.10+.

## 1. Spellings, Unix modes, and bit flags

Save this script as `bits_lab.py` and run `python3 bits_lab.py`:

```python
print("255 in bin/oct/hex:", bin(255), oct(255), hex(255), int("ff", 16))

mode = 0o755
perms = "".join("rwx"[i % 3] if (mode & (1 << (8 - i))) else "-" for i in range(9))
print("0o755 ->", perms)

val, mask = 0b0011, 0b0100
print("has_flag:", (val & mask) != 0)
val |= mask
print("after set:", bin(val), val)
val &= ~mask
print("after clear:", bin(val), val)
val ^= mask
print("after toggle:", bin(val), val)
```

Expected output:

```text
255 in bin/oct/hex: 0b11111111 0o377 0xff 255
0o755 -> rwxr-xr-x
has_flag: False
after set: 0b111 7
after clear: 0b11 3
after toggle: 0b111 7
```

Experiment: change `mode = 0o640` and predict the 9-character permission string before re-running (`rw-r-----`).

## 2. Counting 1-bits, 8-bit wrapping, and two's complement

Run this CLI experiment to check edge cases (`0`, `255`, byte overflow, and negative signed bytes):

```bash
python3 -c '
def count_bits(n):
    c = 0
    while n > 0:
        c += n & 1
        n >>= 1
    return c

def to_signed(value, bits):
    sign = 1 << (bits - 1)
    return value - (1 << bits) if (value & sign) else value

print("count_bits:", [(x, count_bits(x)) for x in (0, 13, 255)])
print("signed 8-bit:", [(x, to_signed(x, 8)) for x in (0, 127, 128, 255)])
print("8-bit wrap:", (255 + 2) & 0xFF)
'
```

Expected output:

```text
count_bits: [(0, 0), (13, 3), (255, 8)]
signed 8-bit: [(0, 0), (127, 127), (128, -128), (255, -1)]
8-bit wrap: 1
```

Notice how Python integers do not wrap automatically (`255 + 2 == 257`), so `& 0xFF` keeps the low 8 bits, and bit 7 (`128`) acts as `-128` in signed 8-bit two's complement.

## セルフチェック（日本語）

- [ ] `255`・`0o377`・`0xff`・`0b11111111` が同じ整数であることを REPL/CLI で確認した。
- [ ] `&`（判定）、`|`（オン）、`& ~mask`（オフ）、`^`（反転）の役割の違いを説明できる。
- [ ] `count_bits(0) == 0`、8ビット符号付きの境界 `127` / `-128` / `-1`、および `& 0xFF` によるマスクを確認した。
