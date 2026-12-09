"""Exercises for "List comprehensions".

Replace each `raise NotImplementedError` with your solution.
"""


def clean_hostnames(names):
    """Strip surrounding whitespace, lowercase, and drop blank strings.

    Do not mutate `names`.

    >>> clean_hostnames([" Web01 ", "  ", "", "DB01"])
    ['web01', 'db01']
    """
    raise NotImplementedError


def label_latencies(times_ms, limit_ms):
    """Return 'slow' for each value > limit_ms and 'ok' otherwise.

    Do not mutate `times_ms`.

    >>> label_latencies([120, 500, 800], 500)
    ['ok', 'ok', 'slow']
    """
    raise NotImplementedError


def flatten_even(matrix):
    """Flatten a 2D list of integers and keep only even numbers in order.

    Do not mutate `matrix`.

    >>> flatten_even([[1, 2, 3], [4, 5], [6]])
    [2, 4, 6]
    """
    raise NotImplementedError
