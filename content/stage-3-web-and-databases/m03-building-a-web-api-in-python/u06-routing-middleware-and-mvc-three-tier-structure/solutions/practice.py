def match_path(template, path):
    template_parts = template.split("/")
    path_parts = path.split("/")
    if len(template_parts) != len(path_parts):
        return None
    params = {}
    for expected, actual in zip(template_parts, path_parts):
        if expected.startswith("{") and expected.endswith("}"):
            if actual == "":
                return None
            params[expected[1:-1]] = actual
        elif expected != actual:
            return None
    return params


def trace_request(handler, method, path, events):
    events.append(("start", method, path))
    response = handler(method, path)
    events.append(("end", response[0]))
    return response


def restart_decision(load_state, name):
    state = load_state(name)
    if state is None:
        return "missing"
    if state == "down":
        return "allowed"
    return "blocked"
