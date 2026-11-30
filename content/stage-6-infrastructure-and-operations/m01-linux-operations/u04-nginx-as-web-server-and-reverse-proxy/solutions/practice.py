def route_request(path, files):
    if path == "/api":
        return "redirect"
    if path.startswith("/api/"):
        return "proxy"
    if path in files:
        return "static"
    return "missing"


def upstream_path(path, strip_prefix):
    if strip_prefix:
        return "/" + path[len("/api/"):]
    return path


def client_status(route, upstream_state, reply):
    local_status = {"redirect": 308, "static": 200, "missing": 404}
    if route in local_status:
        return local_status[route]
    if upstream_state == "refused":
        return 502
    if upstream_state == "timeout":
        return 504
    return reply
