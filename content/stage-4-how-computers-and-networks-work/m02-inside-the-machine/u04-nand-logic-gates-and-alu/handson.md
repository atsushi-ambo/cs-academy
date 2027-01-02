# Terminal Lab: Verify NAND Truth Tables, Ripple-Carry Adder, and 8-bit ALU

このラボでは `python3` を使って、NANDだけで作った4つの論理ゲート、LSB→MSBのリップルキャリー加算器、そして8ビットALUのフラグを検証します。

## Step 1: NAND だけで全真理値表を出力する

```sh
python3 - <<'EOF'
def nand_gate_suite(a, b):
    def nand(x, y):
        return 0 if (x == 1 and y == 1) else 1

    not_a = nand(a, a)
    ab = nand(a, b)
    and_ab = nand(ab, ab)
    or_ab = nand(nand(a, a), nand(b, b))
    xor_ab = nand(nand(a, ab), nand(b, ab))
    return {"NOT": not_a, "AND": and_ab, "OR": or_ab, "XOR": xor_ab}

for a in (0, 1):
    for b in (0, 1):
        print(f"({a}, {b}) -> {nand_gate_suite(a, b)}")
EOF
```

期待される出力：

```text
(0, 0) -> {'NOT': 1, 'AND': 0, 'OR': 0, 'XOR': 0}
(0, 1) -> {'NOT': 1, 'AND': 0, 'OR': 1, 'XOR': 1}
(1, 0) -> {'NOT': 0, 'AND': 0, 'OR': 1, 'XOR': 1}
(1, 1) -> {'NOT': 0, 'AND': 1, 'OR': 1, 'XOR': 0}
```

## Step 2: Ripple-Carry Adder と 8ビット ALU を動かす

```sh
python3 - <<'EOF'
def ripple_carry_add(bits_a, bits_b):
    if len(bits_a) != len(bits_b):
        raise ValueError("Bit lists must have equal length")

    def half_adder(x, y):
        return x ^ y, x & y

    def full_adder(x, y, cin):
        s1, c1 = half_adder(x, y)
        s2, c2 = half_adder(s1, cin)
        return s2, c1 | c2

    carry = 0
    rev_sum = []
    for i in range(len(bits_a) - 1, -1, -1):
        s, carry = full_adder(bits_a[i], bits_b[i], carry)
        rev_sum.append(s)
    return rev_sum[::-1], carry

def alu_compute(x, y, op):
    x8 = x & 0xFF
    y8 = y & 0xFF
    if op == "ADD":
        r = (x8 + y8) & 0xFF
    elif op == "SUB":
        r = (x8 - y8) & 0xFF
    elif op == "AND":
        r = x8 & y8
    elif op == "OR":
        r = x8 | y8
    elif op == "XOR":
        r = x8 ^ y8
    elif op == "NOT_X":
        r = (~x8) & 0xFF
    else:
        raise ValueError(f"Unknown op: {op}")
    return {"result": r, "zero": r == 0, "negative": bool(r & 0x80)}

print("0101 + 0011 =", ripple_carry_add([0, 1, 0, 1], [0, 0, 1, 1]))
print("1111 + 0001 =", ripple_carry_add([1, 1, 1, 1], [0, 0, 0, 1]))
print("ALU SUB 0-1:", alu_compute(0, 1, "SUB"))
print("ALU ADD 200+56:", alu_compute(200, 56, "ADD"))
print("ALU NOT_X 0:", alu_compute(0, 0, "NOT_X"))
EOF
```

期待される出力：`0101 + 0011 = ([1, 0, 0, 0], 0)`、`ALU SUB 0-1: {'result': 255, 'zero': False, 'negative': True}`。

## Step 3: 壊して観察する

1. Step 2 の `for i in range(len(bits_a) - 1, -1, -1):` を `for i in range(len(bits_a)):` にして（かつ `rev_sum[::-1]` を `rev_sum` にして）`0101 + 0011` がどう壊れるかを観察する。
2. Step 2 の `NOT_X` から `& 0xFF` を外して `(~x8)` にし、Pythonの任意精度整数で `result` が `-1` になることを確認する。

## チェックリスト

- [ ] 4つの入力ペアすべてで `NOT`, `AND`, `OR`, `XOR` の真理値表が一致した。
- [ ] `1111 + 0001` が `([0, 0, 0, 0], 1)` になりキャリーアウトが出た。
- [ ] `alu_compute(200, 56, "ADD")` が `zero: True, negative: False` を返した。
- [ ] 壊して観察する実験で、キャリー方向と `& 0xFF` マスクの役割を確認した。
