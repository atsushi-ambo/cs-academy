def status_class(code):
    if not isinstance(code, int) or isinstance(code, bool):
        return "other"
    if 200 <= code <= 299:
        return "2xx"
    if 300 <= code <= 399:
        return "3xx"
    if 400 <= code <= 499:
        return "4xx"
    if 500 <= code <= 599:
        return "5xx"
    return "other"


def parse_cookie_header(header):
    cookies = {}
    for part in header.split(";"):
        item = part.strip()
        if "=" not in item:
            continue
        key, val = item.split("=", 1)
        key = key.strip()
        if key:
            cookies[key] = val.strip()
    return cookies


def build_set_cookie(name, value, http_only=True, secure=True, max_age=None):
    parts = [f"{name}={value}"]
    if max_age is not None:
        parts.append(f"Max-Age={max_age}")
    if http_only:
        parts.append("HttpOnly")
    if secure:
        parts.append("Secure")
    return "; ".join(parts)
