def build_url(host, port=443, scheme="https", path="/"):
    if not path.startswith("/"):
        path = "/" + path
    return f"{scheme}://{host}:{port}{path}"


def add_header(name, value, headers=None):
    result = {} if headers is None else dict(headers)
    result[name] = value
    return result


def merge_config(base, **overrides):
    merged = dict(base)
    merged.update(overrides)
    return merged
