def disk_state(used):
    """Return "missing" for None or "invalid" for integers outside 0 through 100.
    For valid readings, return "critical" at 95 or higher, "warning" at 80 or higher, and "ok" below 80.
    used is None or an integer from -1000 to 1000.
    Examples: disk_state(0) returns "ok". disk_state(95) returns "critical".
    """
    if used is None:
        return "missing"
    if not 0 <= used <= 100:
        return "invalid"
    if used >= 95:
        return "critical"
    if used >= 80:
        return "warning"
    return "ok"


def status_group(code):
    """Return "info", "success", "redirect", "client error", or "server error" for the 100s through 500s.
    Return "invalid" outside 100 through 599. code is an integer from -1000 to 1000.
    Examples: status_group(302) returns "redirect". status_group(600) returns "invalid".
    """
    if not 100 <= code < 600:
        return "invalid"
    if code < 200:
        return "info"
    elif code < 300:
        return "success"
    elif code < 400:
        return "redirect"
    elif code < 500:
        return "client error"
    else:
        return "server error"


def retry_action(code, attempts_left):
    """code is an integer from 100 through 599. attempts_left is an integer from 0 through 10.
    Return "stop" if no attempts remain.
    Otherwise return "wait" for 429 or 503, "retry" for any other 500 through 599,
    and "stop" for everything else.
    Examples: retry_action(503, 1) returns "wait". retry_action(503, 0) returns "stop".
    """
    if attempts_left == 0:
        return "stop"
    if code == 429 or code == 503:
        return "wait"
    if 500 <= code < 600:
        return "retry"
    return "stop"
