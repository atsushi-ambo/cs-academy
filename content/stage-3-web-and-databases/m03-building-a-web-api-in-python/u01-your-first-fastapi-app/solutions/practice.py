def find_handler(routes, method, path):
    return routes.get((method, path))


def request_path(target):
    return target.split("?", 1)[0]


def respond(routes, method, path, query):
    import json

    handler = routes.get((method, path))
    if handler is None:
        for _, known_path in routes:
            if known_path == path:
                return 405, json.dumps({"error": "method not allowed"})
        return 404, json.dumps({"error": "not found"})
    return 200, json.dumps(handler(query))
