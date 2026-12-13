"""Exercises for "Parsing a log file".

Replace each `raise NotImplementedError` with your solution.
"""


def parse_log_line(line):
    """Parse a line of the form '[LEVEL] host: message' into a dict.

    Normalize `level` to uppercase and strip surrounding whitespace from
    `host` and `message`. Return None if the line is blank, a comment (#),
    or malformed (missing brackets, colon, host, or message).

    >>> parse_log_line("[error] api01: upstream 10.0.0.5:8080 refused")
    {'level': 'ERROR', 'host': 'api01', 'message': 'upstream 10.0.0.5:8080 refused'}
    """
    raise NotImplementedError


def count_by_level(lines):
    """Count valid log lines grouped by uppercase severity level.

    Skip blank, comment, and malformed lines.

    >>> count_by_level(["[INFO] web01: ok", "", "[ERROR] db01: down", "[INFO] web01: done"])
    {'INFO': 2, 'ERROR': 1}
    """
    raise NotImplementedError


def extract_host_errors(lines, host):
    """Return a list of ERROR messages for `host` in order.

    Skip blank, comment, malformed lines, non-ERROR entries, and other hosts.

    >>> extract_host_errors(["[ERROR] db01: disk full", "[INFO] db01: ok"], "db01")
    ['disk full']
    """
    raise NotImplementedError
