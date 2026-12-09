"""Exercises for "Sets".

Replace each `raise NotImplementedError` with your solution.
"""


def unique_count(items):
    """Return the number of distinct values in `items`.

    Do not mutate `items`.

    >>> unique_count(["web", "db", "web", "cache"])
    3
    """
    raise NotImplementedError


def inventory_diff(expected, actual):
    """Compare `expected` and `actual` server collections.

    Return a dictionary with two keys:
      - "missing": sorted list of servers in expected but not in actual
      - "extra": sorted list of servers in actual but not in expected

    >>> inventory_diff(["web01", "web02"], ["web02", "cache01"])
    {'missing': ['web01'], 'extra': ['cache01']}
    """
    raise NotImplementedError


def deduplicate_keep_order(items):
    """Return a new list with duplicates removed, keeping first occurrences.

    Use a set to track seen items. Do not mutate `items`.

    >>> deduplicate_keep_order(["web01", "db01", "web01", "cache01", "db01"])
    ['web01', 'db01', 'cache01']
    """
    raise NotImplementedError
