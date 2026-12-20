# Hands-on: Exponents, halvings, and tree levels

Work in a scratch folder outside the course repository using Python 3.10+.

## 1. Doublings vs. halvings (`2 ** k` and `log₂ n`)

Save this script as `log_lab.py` and run `python3 log_lab.py`:

```python
import math

def halvings(n):
    count = 0
    while n > 1:
        n //= 2
        count += 1
    return count

for n in (1, 1000, 1024, 2048, 1_000_000):
    print(f"n={n:<7} halvings={halvings(n):<2} math.log2={math.log2(n):.2f}")
```

Expected output:

```text
n=1       halvings=0  math.log2=0.00
n=1000    halvings=9  math.log2=9.97
n=1024    halvings=10 math.log2=10.00
n=2048    halvings=11 math.log2=11.00
n=1000000 halvings=19 math.log2=19.93
```

Notice that doubling `n` from `1024` to `2048` adds **only 1** halving, and `math.log2(1000)` returns a float (`9.97`), not integer `9`.

## 2. Edge cases: digit counts and binary tree levels

Run this check from your terminal (or Python REPL) to verify zero-input and boundary powers of two:

```bash
python3 -c '
def digits_needed(n, base):
    if n == 0:
        return 1
    c = 0
    while n > 0:
        n //= base
        c += 1
    return c

def levels_needed(count):
    h, cap = 0, 1
    while cap - 1 < count:
        h += 1
        cap *= 2
    return h

print("digits:", [(n, digits_needed(n, 10)) for n in (0, 9, 10, 12345)])
print("levels:", [(c, levels_needed(c)) for c in (0, 1, 7, 8)])
'
```

Expected output:

```text
digits: [(0, 1), (9, 1), (10, 2), (12345, 5)]
levels: [(0, 0), (1, 1), (7, 3), (8, 4)]
```

Notice `7` nodes fit in `3` levels (`2 ** 3 - 1 == 7`), while `8` nodes force a `4`th level. Using `cap - 1 <= count` would overcount at exact powers of two like `7`.

## セルフチェック（日本語）

- [ ] `n` を 2 倍（1024 → 2048）にしても `halvings(n)` が 1 しか増えないことを実験で確認した。
- [ ] `math.log2(1000)` が整数 `9` ではなく浮動小数点数（約 `9.97`）を返すことを確かめた。
- [ ] `n = 0` の桁数が `1`、ノード数 `0` の木の高さが `0`、`7` と `8` で高さが `3` から `4` に変わる境界条件を確認した。
