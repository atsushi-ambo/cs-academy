def count_combinations(n, k):
    """Return the exact integer binomial coefficient C(n, k).

    Return 0 when k < 0 or k > n.
    """
    raise NotImplementedError


def prob_at_least_one(p, trials):
    """Return the probability of at least one success in `trials` independent runs,
    each succeeding with probability `p` (0.0 <= p <= 1.0, trials >= 0).
    """
    raise NotImplementedError


def expected_value(outcomes):
    """Return the expected value as a float given an iterable of (value, probability) pairs."""
    raise NotImplementedError
