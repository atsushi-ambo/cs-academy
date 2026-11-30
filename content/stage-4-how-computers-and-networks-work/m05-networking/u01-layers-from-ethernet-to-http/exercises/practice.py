def wrap_layers(payload, headers):
    """Payload is a string. Headers are 0–8 names in inside-to-outside order. Return nested
    tuples (header, contents). Example: 'GET' and ['TCP', 'IP'] give ('IP', ('TCP', 'GET')).
    """
    raise NotImplementedError


def read_status(line):
    """Input is a string of at most 120 characters, with fields split by spaces. Return the
    status token as text if field 1 is HTTP/1.1 and field 2 exists. Return None otherwise.
    Example: 'HTTP/1.1 204 No Content' gives '204'.
    """
    raise NotImplementedError


def first_failed(checks):
    """Checks is a list of four Booleans for link, IP, TCP, HTTP in order. Return the first
    failing name in that spelling, or 'OK'. Example: [True, True, False, False] gives 'TCP'.
    """
    raise NotImplementedError
