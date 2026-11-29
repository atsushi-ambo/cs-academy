def to_binary(n):
    """Return n as binary text made of 0 and 1, with no prefix and no leading zeros.
    to_binary(0) is '0'. Input: an integer from 0 to 1,000,000.
    Do not use bin(), format(), or an f-string with a format code.
    Example: to_binary(13) gives '1101'.
    """
    if n == 0:
        return "0"
    bits = ""
    while n > 0:
        bits = str(n % 2) + bits
        n = n // 2
    return bits


def from_binary(text):
    """Return the number written by binary text. The text has 1 to 20 characters of 0 and 1.
    Do not call int() with a base. Leading zeros are allowed.
    Example: from_binary('1011') gives 11.
    """
    total = 0
    for ch in text:
        total = total * 2 + int(ch)
    return total


def bits_needed(n):
    """Return the smallest number of binary digits that can write n, with no leading zeros.
    bits_needed(0) is 1, because 0 is written as one digit. Input: an integer from 0 to 1,000,000,000.
    Do not use bin(), format(), len of a binary text, or bit_length.
    Example: bits_needed(255) gives 8 and bits_needed(256) gives 9.
    """
    count = 1
    while n > 1:
        n = n // 2
        count = count + 1
    return count
