def bytes_to_mib(byte_count):
    """Return the size in MiB as a float. Keep any fraction.
    byte_count is an integer from 0 through 2 ** 40.
    Example: bytes_to_mib(1572864) returns 1.5.
    """
    return byte_count / (2 ** 20)


def block_position(offset, block_size):
    """Return a tuple (block_number, byte_in_block) using floor division.
    offset is an integer from -1,000,000 to 1,000,000.
    block_size is an integer from 1 to 4096.
    Example: block_position(-1, 8) returns (-1, 7).
    """
    return divmod(offset, block_size)


def combined_mib(first_bytes, second_bytes):
    """Return the total size in MiB as a float rounded to two decimal places.
    Both counts are integers from 0 through 2 ** 40.
    Add the raw counts before rounding. Use Python's round rule.
    Example: combined_mib(393216, 393216) returns 0.75.
    """
    return round((first_bytes + second_bytes) / (2 ** 20), 2)
