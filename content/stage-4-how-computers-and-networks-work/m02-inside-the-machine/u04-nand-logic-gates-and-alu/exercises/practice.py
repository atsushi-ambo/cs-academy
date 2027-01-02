def nand_gate_suite(a, b):
    """Compute NOT(a), AND(a, b), OR(a, b), and XOR(a, b) using ONLY NAND.

    Inputs `a` and `b` are 0 or 1. Define a nested `nand(x, y)` primitive and
    derive all four gates exclusively by composing calls to `nand`.

    Return {"NOT": ..., "AND": ..., "OR": ..., "XOR": ...}.
    """
    raise NotImplementedError("Implement nand_gate_suite")


def ripple_carry_add(bits_a, bits_b):
    """Add two equal-length MSB-first lists of 0/1 bits.

    Raise ValueError if `len(bits_a) != len(bits_b)`.
    Build the addition from nested half-adder and full-adder helper functions,
    rippling carries from the least-significant bit (rightmost) to the
    most-significant bit (leftmost).

    Return `(sum_bits, carry_out)`.
    """
    raise NotImplementedError("Implement ripple_carry_add")


def alu_compute(x, y, op):
    """Run an 8-bit unsigned ALU operation on `x` and `y`.

    Inputs and output are masked with `0xFF`. Supported operations:
    - "ADD": (x + y) & 0xFF
    - "SUB": (x - y) & 0xFF
    - "AND": x & y
    - "OR":  x | y
    - "XOR": x ^ y
    - "NOT_X": (~x) & 0xFF

    Raise ValueError for any unknown `op`.
    Return {"result": r, "zero": r == 0, "negative": bool(r & 0x80)}.
    """
    raise NotImplementedError("Implement alu_compute")
