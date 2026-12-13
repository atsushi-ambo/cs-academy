"""Exercises for "Regular expressions (basics)".

Replace each `raise NotImplementedError` with your solution.
"""


def extract_ipv4s(text):
    """Return a list of valid IPv4 address strings found in `text`.

    Each octet must be an integer from 0 to 255 inclusive.

    >>> extract_ipv4s("from 10.0.0.5 to 192.168.1.1 (bad: 999.1.2.3)")
    ['10.0.0.5', '192.168.1.1']
    """
    raise NotImplementedError


def redact_tokens(text):
    """Replace every 'token=<value>' (letters, digits, '_', '-') with 'token=[REDACTED]'.

    >>> redact_tokens("req token=abc-123_x ok")
    'req token=[REDACTED] ok'
    """
    raise NotImplementedError


def parse_request_line(line):
    """Parse an HTTP request line like 'GET /health HTTP/1.1' into (method, path, version).

    `method` is uppercase letters, `path` starts with '/' with no spaces,
    and `version` is digits.digits. Return None if `line` (after strip) does not match.

    >>> parse_request_line("POST /v1/chat HTTP/1.1")
    ('POST', '/v1/chat', '1.1')
    """
    raise NotImplementedError
