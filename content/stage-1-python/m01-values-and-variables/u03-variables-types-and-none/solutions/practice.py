def read_seconds(raw):
    """Return seconds as a float from a text reading in milliseconds.
    A millisecond is one thousandth of a second. raw is a string up to 16 characters.
    It holds a number from 0 to 100,000 (fractions allowed), or is empty or all whitespace.
    Let ValueError reach the caller for empty or whitespace-only text.
    Example: read_seconds(" 1250.5 ") returns 1.2505.
    """
    return float(raw) / 1000


def field_label(value):
    """Return "[missing]" for None. Otherwise return the original text inside square brackets.
    Keep all whitespace. value is None or a string up to 80 characters.
    Examples: field_label("") returns "[]". field_label("0") returns "[0]".
    """
    if value is None:
        return "[missing]"
    return f"[{value}]"


def read_queue_count(raw):
    """Return None for None. Convert whole-number text to an integer.
    raw is None or a string up to 16 characters. For other text, let ValueError reach the caller.
    Examples: read_queue_count(" 0 ") returns 0. read_queue_count("") raises ValueError.
    """
    if raw is None:
        return None
    return int(raw)
