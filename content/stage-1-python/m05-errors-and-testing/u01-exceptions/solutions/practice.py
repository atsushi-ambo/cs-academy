def parse_port(text):
    try:
        port = int(text)
    except ValueError:
        raise ValueError("port must be an integer")
    if port < 1 or port > 65535:
        raise ValueError("port must be 1 to 65535")
    return port


def record_attempt(read, events):
    try:
        return read()
    finally:
        events.append("finished")


def read_with_retry(read, limit):
    for attempt in range(1, limit + 1):
        try:
            return read()
        except TimeoutError:
            if attempt == limit:
                raise
