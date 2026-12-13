def count_combinations(n, k):
    """Return the exact integer binomial coefficient C(n, k)."""
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    result = 1
    for i in range(1, k + 1):
        result = result * (n - k + i) // i
    return result


def prob_at_least_one(p, trials):
    """Return the probability of at least one success in `trials` independent runs."""
    return float(1.0 - (1.0 - p) ** trials)


def expected_value(outcomes):
    """Return the expected value as a float given (value, probability) pairs."""
    return float(sum(value * prob for value, prob in outcomes))
