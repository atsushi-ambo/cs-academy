def min_max_pair(values):
    if not values:
        raise ValueError("values must not be empty")
    return (min(values), max(values))


def head_and_rest(items):
    if not items:
        raise ValueError("items must not be empty")
    first, *rest = items
    return (first, rest)


def build_port_map(endpoints):
    port_map = {}
    for host, port, service in endpoints:
        port_map[(host, port)] = service
    return port_map
