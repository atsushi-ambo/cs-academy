"""Exercises for "Tuples and unpacking".

Replace each `raise NotImplementedError` with your solution.
"""


def min_max_pair(values):
    """Return a tuple (smallest, largest) from `values`.

    Raise ValueError if `values` is empty. Do not mutate `values`.

    >>> min_max_pair([8, 3, 12, 5])
    (3, 12)
    """
    raise NotImplementedError


def head_and_rest(items):
    """Return a tuple (first_item, rest_as_list) using star unpacking.

    Raise ValueError if `items` is empty. Do not mutate `items`.

    >>> head_and_rest(["web01", "web02", "db01"])
    ('web01', ['web02', 'db01'])
    """
    raise NotImplementedError


def build_port_map(endpoints):
    """Build a dictionary mapping (host, port) tuples to service names.

    `endpoints` is a sequence of (host, port, service) tuples.

    >>> build_port_map([("web01", 80, "http"), ("web01", 443, "https")])
    {('web01', 80): 'http', ('web01', 443): 'https'}
    """
    raise NotImplementedError
