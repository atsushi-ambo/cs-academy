"""Exercises for "Dictionaries".

Replace each `raise NotImplementedError` with your solution.
"""


def count_words(words):
    """Return a dictionary mapping each word in `words` to its frequency.

    Do not mutate `words`.

    >>> count_words(["ok", "err", "ok"])
    {'ok': 2, 'err': 1}
    """
    raise NotImplementedError


def invert_unique(mapping):
    """Return a new dictionary with keys and values swapped.

    Raise ValueError if two keys share the same value. Do not mutate `mapping`.

    >>> invert_unique({"http": 80, "https": 443})
    {80: 'http', 443: 'https'}
    """
    raise NotImplementedError


def group_by_role(servers):
    """Group (host, role) pairs into a dict mapping each role to a list of hosts.

    Keep hosts in their original order. Do not mutate `servers`.

    >>> group_by_role([("web01", "web"), ("db01", "db"), ("web02", "web")])
    {'web': ['web01', 'web02'], 'db': ['db01']}
    """
    raise NotImplementedError
