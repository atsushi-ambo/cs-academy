def parse_log_line(line):
    cleaned = line.strip()
    if not cleaned or cleaned.startswith("#") or not cleaned.startswith("["):
        return None
    tag, sep, rest = cleaned.partition(" ")
    if not sep or not tag.endswith("]") or len(tag) <= 2:
        return None
    host, colon, message = rest.partition(":")
    level = tag[1:-1].strip().upper()
    host = host.strip()
    message = message.strip()
    if not level or not colon or not host or not message:
        return None
    return {"level": level, "host": host, "message": message}


def count_by_level(lines):
    counts = {}
    for raw in lines:
        cleaned = raw.strip()
        if not cleaned or cleaned.startswith("#") or not cleaned.startswith("["):
            continue
        tag, sep, rest = cleaned.partition(" ")
        if not sep or not tag.endswith("]") or len(tag) <= 2:
            continue
        host, colon, message = rest.partition(":")
        level = tag[1:-1].strip().upper()
        if not level or not colon or not host.strip() or not message.strip():
            continue
        counts[level] = counts.get(level, 0) + 1
    return counts


def extract_host_errors(lines, host):
    errors = []
    for raw in lines:
        cleaned = raw.strip()
        if not cleaned or cleaned.startswith("#") or not cleaned.startswith("["):
            continue
        tag, sep, rest = cleaned.partition(" ")
        if not sep or not tag.endswith("]") or len(tag) <= 2:
            continue
        parsed_host, colon, message = rest.partition(":")
        level = tag[1:-1].strip().upper()
        parsed_host = parsed_host.strip()
        message = message.strip()
        if not level or not colon or not parsed_host or not message:
            continue
        if level == "ERROR" and parsed_host == host:
            errors.append(message)
    return errors
