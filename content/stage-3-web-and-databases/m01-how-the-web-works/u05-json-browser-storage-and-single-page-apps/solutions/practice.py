def save_pins(storage, key, pins):
    import json

    storage[key] = json.dumps(pins)


def load_pins(storage, key):
    import json

    value = storage.get(key)
    if value is None:
        return []
    try:
        pins = json.loads(value)
    except json.JSONDecodeError:
        return []
    if not isinstance(pins, list):
        return []
    for pin in pins:
        if not isinstance(pin, str):
            return []
    return pins


def open_view(history, routes, path):
    history.append(path)
    return routes.get(path, "Not found")
