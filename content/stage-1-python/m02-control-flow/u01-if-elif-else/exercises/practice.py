def disk_state(used):
    """Return "missing" for None or "invalid" for integers outside 0 through 100.
    For valid readings, return "critical" at 95 or higher, "warning" at 80 or higher, and "ok" below 80.
    used is None or an integer from -1000 to 1000.
    Examples: disk_state(0) returns "ok". disk_state(95) returns "critical".
    """
    raise NotImplementedError


def status_group(code):
    """Return "info", "success", "redirect", "client error", or "server error" for the 100s through 500s.
    Return "invalid" outside 100 through 599. code is an integer from -1000 to 1000.
    Examples: status_group(302) returns "redirect". status_group(600) returns "invalid".
    """
    raise NotImplementedError


def retry_action(code, attempts_left):
    """code is an integer from 100 through 599. attempts_left is an integer from 0 through 10.
    Return "stop" if no attempts remain.
    Otherwise return "wait" for 429 or 503, "retry" for any other 500 through 599,
    and "stop" for everything else.
    Examples: retry_action(503, 1) returns "wait". retry_action(503, 0) returns "stop".
    """
    raise NotImplementedError
