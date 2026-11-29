def is_worker(name):
    """Return a Boolean. True means name starts with the lowercase character "w".
    name is a string of up to 40 characters and can be empty.
    Examples: is_worker("web") returns True. is_worker("") returns False.
    """
    return bool(name) and name[0] == "w"


def within_budget(latency, limit):
    """Return True only when a reading exists and 0 <= latency < limit.
    latency is None or an integer from -1000 to 10,000.
    limit is an integer from 1 to 10,000. Example: within_budget(0, 100) returns True.
    """
    return latency is not None and 0 <= latency < limit


def should_page(latency, errors, maintenance):
    """Return True when there is no maintenance and either threshold is met.
    The thresholds are latency of at least 250 ms or at least 5 errors.
    latency and errors are integers from 0 to 10,000. maintenance is a Boolean.
    Example: should_page(300, 0, True) returns False.
    """
    return (latency >= 250 or errors >= 5) and not maintenance
