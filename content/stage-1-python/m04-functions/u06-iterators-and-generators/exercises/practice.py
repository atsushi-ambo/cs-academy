"""Exercises for "Iterators, generators, and lazy pipelines".

Replace each `raise NotImplementedError` with your solution.
"""


def even_values(nums):
    """Yield only even integers from any iterable `nums` in order.

    Must be a generator function (use `yield`).

    >>> list(even_values([1, 2, 3, 4, 6]))
    [2, 4, 6]
    """
    raise NotImplementedError


def stream_errors(lines, keyword="ERROR"):
    """Yield stripped lines containing `keyword` (case-sensitive).

    Must be a generator function so large streams use O(1) extra memory.

    >>> list(stream_errors([" INFO ok\\n", " ERROR fail\\n"], "ERROR"))
    ['ERROR fail']
    """
    raise NotImplementedError


def take_window(iterable, start, count):
    """Return a list of up to `count` items starting at index `start`.

    Use `itertools.islice` so it works on one-shot or infinite iterators.
    Return [] if count <= 0.

    >>> take_window(iter([10, 20, 30, 40, 50]), 1, 3)
    [20, 30, 40]
    """
    raise NotImplementedError
