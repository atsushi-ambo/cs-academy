def encode_twos_complement(value, bits):
    """Encode a signed integer in `bits`-wide two's complement binary string.

    Raise ValueError if `bits < 1` or if `value` is outside the signed range
    `[-2**(bits - 1), 2**(bits - 1) - 1]`.

    Return a `bits`-character string of '0' and '1' characters.
    """
    raise NotImplementedError("Implement encode_twos_complement")


def decode_endian_uint(byte_list, order):
    """Decode a list of byte ints (0..255) into an unsigned integer.

    `order` must be `"big"` or `"little"`. Raise ValueError on an invalid
    `order` or if any element is not an integer in `0..255`.
    An empty list returns `0`.
    """
    raise NotImplementedError("Implement decode_endian_uint")


def run_stack_vm(program):
    """Execute a list of stack VM instruction strings and return the final stack.

    Supported instructions:
    - "PUSH n": push integer `n`
    - "ADD": pop top (`b`) and second top (`a`), push `a + b`
    - "SUB": pop top (`b`) and second top (`a`), push `a - b`
    - "MUL": pop top (`b`) and second top (`a`), push `a * b`
    - "DUP": duplicate the top element
    - "SWAP": swap the top two elements
    - "POP": remove and discard the top element

    Raise ValueError on stack underflow, malformed instructions, or unknown opcodes.
    """
    raise NotImplementedError("Implement run_stack_vm")
