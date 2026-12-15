"""Exercises for "Debugging with print, the debugger, and logging".

Replace each `raise NotImplementedError` with your solution.
"""


def format_debug_state(name, value):
    """Return a debug string '<name>=<repr(value)>' so types and spaces are visible.

    >>> format_debug_state("host", "web01 ")
    "host='web01 '"
    >>> format_debug_state("port", 443)
    'port=443'
    """
    raise NotImplementedError


def filter_by_level(records, min_level="INFO"):
    """Filter (level_name, message) tuples keeping entries >= `min_level`.

    Valid level names are DEBUG, INFO, WARNING, ERROR, CRITICAL.
    Raise ValueError if `min_level` or any record's level is not valid.
    Return a list of matching message strings in original order.

    >>> filter_by_level([("DEBUG", "x"), ("WARNING", "disk")], min_level="INFO")
    ['disk']
    """
    raise NotImplementedError


def collect_log_lines(entries, min_level="INFO"):
    """Emit (level_name, message) entries through a real logging.Logger and return lines.

    Format each line as '%(levelname)s:%(message)s' using logging.Formatter and
    logging.StreamHandler(io.StringIO()). Raise ValueError for unknown level names.

    >>> collect_log_lines([("DEBUG", "skip"), ("ERROR", "boom")], min_level="WARNING")
    ['ERROR:boom']
    """
    raise NotImplementedError
