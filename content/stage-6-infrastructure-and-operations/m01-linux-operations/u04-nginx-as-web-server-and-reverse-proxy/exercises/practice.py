def route_request(path, files):
    raise NotImplementedError


def upstream_path(path, strip_prefix):
    raise NotImplementedError


def client_status(route, upstream_state, reply):
    raise NotImplementedError
