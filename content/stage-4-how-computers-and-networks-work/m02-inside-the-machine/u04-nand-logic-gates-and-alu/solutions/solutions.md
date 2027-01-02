# Solutions for NAND Logic Gates, Adders, and ALU

## `nand_gate_suite`

Define a nested `nand(x, y)` helper returning `0` only when both inputs are `1`, and `1` otherwise. Then construct `NOT(a)` as `nand(a, a)`, `AND(a, b)` by inverting `t = nand(a, b)` via `nand(t, t)`, `OR(a, b)` via De Morgan's law `nand(nand(a, a), nand(b, b))`, and `XOR(a, b)` with four NANDs via `nand(nand(a, t), nand(b, t))`.

## `ripple_carry_add`

First validate that `bits_a` and `bits_b` have equal length (raising `ValueError` otherwise). Nest `half_adder(x, y)` and `full_adder(x, y, cin)` helpers inside the function. Walk indices from `len(bits_a) - 1` down to `0` so carries ripple from LSB to MSB, append each sum bit, and return `(rev_sum[::-1], carry)`.

## `alu_compute`

Mask both inputs to 8 bits (`x & 0xFF`, `y & 0xFF`). Compute the requested operation among `"ADD"`, `"SUB"`, `"AND"`, `"OR"`, `"XOR"`, and `"NOT_X"`, masking every result with `& 0xFF` (raising `ValueError` for unknown opcodes). Return `{"result": r, "zero": r == 0, "negative": bool(r & 0x80)}`.
