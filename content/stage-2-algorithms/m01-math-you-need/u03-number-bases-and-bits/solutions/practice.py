def to_base(n, base):
    """Return n written in the given base (2 to 16), with lowercase digits and no prefix.
    to_base(0, base) is '0'. Input: n from 0 to 10 ** 9.
    Do not use bin, hex, oct, format, or int with a base.
    Example: to_base(255, 16) gives 'ff' and to_base(8, 8) gives '10'.
    """
    digits = "0123456789abcdef"
    if n == 0:
        return "0"
    out = ""
    while n > 0:
        out = digits[n % base] + out
        n = n // base
    return out


def describe_mode(mode):
    """Turn a mode from 0 to 0o777 into the nine-letter text that ls -l shows.
    Order: owner, group, others. For each, r then w then x, or - when the bit is off.
    Test the bits with &. Do not use oct, bin or format.
    Example: describe_mode(0o755) gives 'rwxr-xr-x' and describe_mode(0o640) gives 'rw-r-----'.
    """
    letters = "rwxrwxrwx"
    text = ""
    for i in range(9):
        mask = 1 << (8 - i)
        if (mode & mask) != 0:
            text = text + letters[i]
        else:
            text = text + "-"
    return text


def update_flags(value, turn_on, turn_off):
    """Return value after turning on every bit of turn_on, then turning off every bit of turn_off.
    A bit in both turn_on and turn_off ends up off. Inputs are non-negative integers.
    Use bitwise operators.
    Example: update_flags(0b0101, 0b0010, 0b0100) gives 3.
    """
    return (value | turn_on) & ~turn_off


def count_bits(n):
    """Return how many bits are 1 in the binary form of n. Input: an integer from 0 to 2 ** 64.
    Scan the bits yourself. Do not use bin, format, bit_count, count, hex or oct.
    Example: count_bits(13) gives 3 because 13 is 1101.
    """
    total = 0
    while n > 0:
        total = total + (n & 1)
        n = n >> 1
    return total


def to_signed(value, bits):
    """value is an unsigned number that fits in the given number of bits (1 to 64).
    Return the number it stands for in two's complement.
    Example: to_signed(255, 8) gives -1, to_signed(128, 8) gives -128 and to_signed(127, 8) gives 127.
    Do not use struct, ctypes or from_bytes.
    """
    if value >= 2 ** (bits - 1):
        return value - 2 ** bits
    return value
