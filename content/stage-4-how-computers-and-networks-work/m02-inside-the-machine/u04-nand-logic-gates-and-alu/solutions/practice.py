def nand_gate_suite(a, b):
    """Compute NOT(a), AND(a, b), OR(a, b), and XOR(a, b) using ONLY NAND."""
    def nand(x, y):
        return 0 if (x == 1 and y == 1) else 1

    not_a = nand(a, a)
    t = nand(a, b)
    and_ab = nand(t, t)
    or_ab = nand(nand(a, a), nand(b, b))
    xor_ab = nand(nand(a, t), nand(b, t))
    return {"NOT": not_a, "AND": and_ab, "OR": or_ab, "XOR": xor_ab}


def ripple_carry_add(bits_a, bits_b):
    """Add two equal-length MSB-first lists of 0/1 bits."""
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
    """Run an 8-bit unsigned ALU operation on `x` and `y`."""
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
        raise ValueError(f"Unknown ALU op: {op}")
    return {"result": r, "zero": r == 0, "negative": bool(r & 0x80)}
