"""Exercises for "Type hints, copying, and CLI tools with argparse".

Replace each `raise NotImplementedError` with your solution.
"""

from collections.abc import Callable


def add_item(item: str, bucket: list[str] | None = None) -> list[str]:
    """Append `item` to `bucket`, creating a fresh list when `bucket` is None.

    >>> add_item("a")
    ['a']
    >>> add_item("b")
    ['b']
    """
    raise NotImplementedError


def apply_pipeline(values: list[str], transform: Callable[[str], str]) -> list[str]:
    """Apply `transform` to every string in `values` and return a new list.

    Do not mutate `values`.

    >>> apply_pipeline([" web ", "DB"], lambda s: s.strip().lower())
    ['web', 'db']
    """
    raise NotImplementedError


def parse_health_args(argv: list[str]) -> dict[str, object]:
    """Parse CLI args with argparse and return host, port, and verbose.

    Options:
      --host     required string
      --port     optional int (default 443)
      --verbose  optional flag (action='store_true')

    >>> parse_health_args(["--host", "api01", "--verbose"])
    {'host': 'api01', 'port': 443, 'verbose': True}
    """
    raise NotImplementedError
