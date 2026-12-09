def find_boundary_violations(edges, allowed_deps):
    raise NotImplementedError


def fanout_latency_ms(service_times_ms, mode, overhead_ms=0):
    raise NotImplementedError


def strangler_route(path, routes, default="monolith"):
    raise NotImplementedError


def detect_cycles(graph):
    raise NotImplementedError
