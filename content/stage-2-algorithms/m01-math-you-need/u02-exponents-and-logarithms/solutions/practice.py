def halvings(n):
    """Return how many times n can be halved with // 2 before it reaches 1.
    Input: an integer from 1 to 10 ** 18. Use a loop, not the math module.
    Do not use math, log, bit_length or bin.
    Example: halvings(1000) gives 9.
    """
    count = 0
    while n > 1:
        n = n // 2
        count = count + 1
    return count


def int_log2(n):
    """Return the largest k with 2 ** k <= n. Input: an integer from 1 to 10 ** 18.
    Use a loop. You can double a power of two or count halvings. Do not use math, log, bit_length or bin.
    Example: int_log2(1000) gives 9.
    """
    power = 1
    k = 0
    while power * 2 <= n:
        power = power * 2
        k = k + 1
    return k


def levels_needed(count):
    """Return the smallest number of levels h so that 2 ** h - 1 >= count nodes.
    Zero nodes need 0 levels. Input: count from 0 to 10 ** 12.
    Do not use math, log, bit_length or bin.
    Example: levels_needed(7) gives 3 and levels_needed(8) gives 4.
    """
    levels = 0
    capacity = 0
    while capacity < count:
        levels = levels + 1
        capacity = capacity * 2 + 1
    return levels
