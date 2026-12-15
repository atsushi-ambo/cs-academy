def sum_first_n(n):
    """Return 1 + 2 + ... + n for integer n >= 0 in O(1) time."""
    return n * (n + 1) // 2


def sum_first_odds(n):
    """Return the sum of the first n positive odd integers in O(1) time."""
    return n * n


def first_counterexample(limit):
    """Return the smallest n in 0..limit where n*n + n + 41 is not prime, or None."""
    def is_prime(x):
        if x < 2:
            return False
        d = 2
        while d * d <= x:
            if x % d == 0:
                return False
            d += 1
        return True

    for n in range(limit + 1):
        if not is_prime(n * n + n + 41):
            return n
    return None
