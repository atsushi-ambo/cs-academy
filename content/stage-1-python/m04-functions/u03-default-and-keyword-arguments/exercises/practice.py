"""Exercises for "Default and keyword arguments".

Replace each `raise NotImplementedError` with your solution.
"""


def build_url(host, port=443, scheme="https", path="/"):
    """Build a URL string from host and optional port, scheme, and path.

    If `path` does not start with '/', prepend '/'.

    >>> build_url("api01")
    'https://api01:443/'
    >>> build_url("api01", port=8080, path="health")
    'https://api01:8080/health'
    """
    raise NotImplementedError


def add_header(name, value, headers=None):
    """Return a new dict containing `headers` (if given) plus `name: value`.

    Use None as the default so calls never share a mutable dict, and do not
    mutate the caller's `headers` dict.

    >>> add_header("X-Env", "prod")
    {'X-Env': 'prod'}
    """
    raise NotImplementedError


def merge_config(base, **overrides):
    """Return a new dict combining `base` with any keyword `overrides`.

    Do not mutate `base`.

    >>> merge_config({"timeout": 5, "retries": 3}, timeout=10)
    {'timeout': 10, 'retries': 3}
    """
    raise NotImplementedError
