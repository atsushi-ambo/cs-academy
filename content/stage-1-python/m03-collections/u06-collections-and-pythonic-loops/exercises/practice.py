"""Exercises for "Standard library collections and Pythonic loops".

Replace each `raise NotImplementedError` with your solution.
"""


def top_n_tags(tags, n):
    """Return the `n` most frequent tags in descending count order.

    Break count ties alphabetically. Return [] if n <= 0.

    >>> top_n_tags(["api", "db", "api", "auth", "db"], 2)
    ['api', 'db']
    """
    raise NotImplementedError


def group_ports_by_host(entries):
    """Group (host, port) pairs into a plain dict mapping host -> list of ports.

    Preserve encounter order within each host list.

    >>> group_ports_by_host([("web01", 80), ("db01", 5432), ("web01", 443)])
    {'web01': [80, 443], 'db01': [5432]}
    """
    raise NotImplementedError


def rolling_last(items, size):
    """Return a list containing up to the last `size` items in order.

    Use collections.deque with maxlen. Return [] if size <= 0.

    >>> rolling_last(["a", "b", "c", "d"], 2)
    ['c', 'd']
    """
    raise NotImplementedError
