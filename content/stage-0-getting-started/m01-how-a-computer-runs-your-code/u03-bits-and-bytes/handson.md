# Hands-on: Inspect binary numbers in Python

Open a terminal and run Python 3 in interactive mode (`python3`), or run these commands one block at a time with `python3 -c`.

## 1. Convert between decimal and binary

Run Python's built-in `bin()` and `int(..., 2)` to inspect how integers map to base-2 text:

```sh
python3 -c '
for n in [0, 1, 5, 13, 255]:
    print(f"{n:>3} -> {bin(n):>10} -> 8-bit: {n:08b}")
'
```

Expected output:

```text
  0 ->        0b0 -> 8-bit: 00000000
  1 ->        0b1 -> 8-bit: 00000001
  5 ->      0b101 -> 8-bit: 00000101
 13 ->     0b1101 -> 8-bit: 00001101
255 -> 0b11111111 -> 8-bit: 11111111
```

Now trace your own halving-and-remainder loop for `13` and `0`:

```sh
python3 -c '
def to_binary(n):
    if n == 0:
        return "0"
    bits = ""
    while n > 0:
        rem = n % 2
        print(f"n={n:2d} -> n//2={n//2:2d}, rem={rem}")
        bits = str(rem) + bits
        n //= 2
    return bits

print("result(13):", to_binary(13))
print("result(0):", to_binary(0))
'
```

Expected output:

```text
n=13 -> n//2= 6, rem=1
n= 6 -> n//2= 3, rem=0
n= 3 -> n//2= 1, rem=1
n= 1 -> n//2= 0, rem=1
result(13): 1101
result(0): 0
```

## 2. Edge-case experiments

Check what happens at the 8-bit boundary (`255` vs `256`), and what happens if you forget the base `2` in `int()`:

```sh
python3 -c '
print("8-bit max:", 2**8 - 1, f"{255:b}", "len =", len(f"{255:b}"))
print("next int :", 2**8,     f"{256:b}", "len =", len(f"{256:b}"))
print("int(\"101\")    =", int("101"))
print("int(\"101\", 2) =", int("101", 2))
'
```

Expected output:

```text
8-bit max: 255 11111111 len = 8
next int : 256 100000000 len = 9
int("101")    = 101
int("101", 2) = 5
```

Notice that `256` needs a 9th bit, and `int("101")` without `, 2` reads `"101"` as base-10 (`101`), not binary (`5`).

## セルフチェック（日本語）

- [ ] `bin(13)` の出力と、2で割った余りを下から（左へ）並べた結果 `1101` が一致することを確認した。
- [ ] `0` を特別扱いしないと `while n > 0` が1回も回らず空文字になる理由を説明できる。
- [ ] 8ビットで表せるパターンの総数（256通り）と最大値（255）が1ずれる理由を説明できる。
- [ ] `int("101")` と `int("101", 2)` の違いを自分の言葉で説明できる。
