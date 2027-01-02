def encode_twos_complement(value, bits):
    """Encode a signed integer in `bits`-wide two's complement binary string."""
    if bits < 1:
        raise ValueError("bits must be >= 1")
    lo = -(1 << (bits - 1))
    hi = (1 << (bits - 1)) - 1
    if value < lo or value > hi:
        raise ValueError("value out of two's complement range")
    mask = (1 << bits) - 1
    return format(value & mask, f"0{bits}b")


def decode_endian_uint(byte_list, order):
    """Decode a list of byte ints (0..255) into an unsigned integer."""
    if order not in ("big", "little"):
        raise ValueError(f"Invalid byte order: {order}")
    for b in byte_list:
        if isinstance(b, bool) or not isinstance(b, int) or b < 0 or b > 255:
            raise ValueError(f"Byte out of range: {b}")
    seq = byte_list if order == "big" else reversed(byte_list)
    value = 0
    for b in seq:
        value = (value << 8) | b
    return value


def run_stack_vm(program):
    """Execute a list of stack VM instruction strings and return the final stack."""
    stack = []
    for raw in program:
        parts = raw.strip().split()
        if not parts:
            raise ValueError("Empty instruction")
        op = parts[0]
        if op == "PUSH":
            if len(parts) != 2:
                raise ValueError(f"Malformed PUSH instruction: {raw}")
            stack.append(int(parts[1]))
        elif op in ("ADD", "SUB", "MUL", "SWAP"):
            if len(parts) != 1:
                raise ValueError(f"Unexpected operand: {raw}")
            if len(stack) < 2:
                raise ValueError(f"Stack underflow on {op}")
            if op == "ADD":
                top = stack.pop()
                second = stack.pop()
                stack.append(second + top)
            elif op == "SUB":
                top = stack.pop()
                second = stack.pop()
                stack.append(second - top)
            elif op == "MUL":
                top = stack.pop()
                second = stack.pop()
                stack.append(second * top)
            else:
                stack[-1], stack[-2] = stack[-2], stack[-1]
        elif op in ("DUP", "POP"):
            if len(parts) != 1:
                raise ValueError(f"Unexpected operand: {raw}")
            if len(stack) < 1:
                raise ValueError(f"Stack underflow on {op}")
            if op == "DUP":
                stack.append(stack[-1])
            else:
                stack.pop()
        else:
            raise ValueError(f"Unknown instruction: {raw}")
    return stack
