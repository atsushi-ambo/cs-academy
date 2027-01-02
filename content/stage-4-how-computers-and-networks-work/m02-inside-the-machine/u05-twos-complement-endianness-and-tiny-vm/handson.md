# Terminal Lab: Two's Complement, Endianness, and Tiny Stack VM

このラボでは `python3` を使って、2の補数エンコード、エンディアン復号、スタックVMの実行を手元で確認します。

## Step 1: 2の補数とエンディアンを確かめる

```sh
python3 - <<'EOF'
def encode_twos_complement(value, bits):
    if bits < 1:
        raise ValueError("bits must be >= 1")
    lo = -(1 << (bits - 1))
    hi = (1 << (bits - 1)) - 1
    if value < lo or value > hi:
        raise ValueError(f"{value} out of range for {bits}-bit signed int")
    return format(value & ((1 << bits) - 1), f"0{bits}b")

def decode_endian_uint(byte_list, order):
    if order not in ("big", "little"):
        raise ValueError(f"Invalid byte order: {order}")
    for b in byte_list:
        if isinstance(b, bool) or not isinstance(b, int) or not (0 <= b <= 255):
            raise ValueError(f"Invalid byte: {b}")
    seq = byte_list if order == "big" else reversed(byte_list)
    value = 0
    for b in seq:
        value = (value << 8) | b
    return value

for v in [-128, -1, 0, 1, 127]:
    print(f"{v:>4} -> {encode_twos_complement(v, 8)}")
port = [0x00, 0x50]
print("HTTP port big-endian:   ", decode_endian_uint(port, "big"))
print("HTTP port little-endian:", decode_endian_uint(port, "little"))
EOF
```

期待される出力：

```text
-128 -> 10000000
  -1 -> 11111111
   0 -> 00000000
   1 -> 00000001
 127 -> 01111111
HTTP port big-endian:    80
HTTP port little-endian: 20480
```

## Step 2: スタック VM で式を実行する

`(10 - 3) * (2 + 4)` をスタック命令列で実行してみましょう。

```sh
python3 - <<'EOF'
def run_stack_vm(program):
    stack = []
    for raw in program:
        parts = raw.strip().split()
        if not parts:
            raise ValueError("Empty instruction")
        op = parts[0]
        if op == "PUSH":
            if len(parts) != 2:
                raise ValueError(f"Invalid PUSH: {raw}")
            stack.append(int(parts[1]))
        elif op in ("ADD", "SUB", "MUL", "SWAP"):
            if len(stack) < 2:
                raise ValueError(f"Stack underflow on {op}")
            if len(parts) != 1:
                raise ValueError(f"Unexpected argument on {raw}")
            if op == "ADD":
                b, a = stack.pop(), stack.pop()
                stack.append(a + b)
            elif op == "SUB":
                b, a = stack.pop(), stack.pop()
                stack.append(a - b)
            elif op == "MUL":
                b, a = stack.pop(), stack.pop()
                stack.append(a * b)
            else:
                stack[-1], stack[-2] = stack[-2], stack[-1]
        elif op in ("DUP", "POP"):
            if len(stack) < 1:
                raise ValueError(f"Stack underflow on {op}")
            if len(parts) != 1:
                raise ValueError(f"Unexpected argument on {raw}")
            if op == "DUP":
                stack.append(stack[-1])
            else:
                stack.pop()
        else:
            raise ValueError(f"Unknown instruction: {raw}")
    return stack

prog = ["PUSH 10", "PUSH 3", "SUB", "PUSH 2", "PUSH 4", "ADD", "MUL"]
print("Result:", run_stack_vm(prog))
EOF
```

期待される出力：`Result: [42]`

## Step 3: 壊して観察する

1. Step 1 の `hi = (1 << (bits - 1)) - 1` から `- 1` を外し、`encode_twos_complement(128, 8)` がエラーにならず **`10000000`（`-128`）** を返してしまうことを観察する。
2. Step 2 の `SUB` を `stack.append(b - a)` に変え、`(10 - 3) * (2 + 4)` が `[42]` ではなく `[-42]` に反転することを観察する。

## チェックリスト

- [ ] `-128 -> 10000000` と `127 -> 01111111` の出力を確認した。
- [ ] `[0x00, 0x50]` が big-endian で `80`、little-endian で `20480` になることを確認した。
- [ ] スタックVMが `[42]` を返した。
- [ ] 壊して観察する実験で、非対称上限と `SUB` のオペランド順序の重要性を確かめた。
