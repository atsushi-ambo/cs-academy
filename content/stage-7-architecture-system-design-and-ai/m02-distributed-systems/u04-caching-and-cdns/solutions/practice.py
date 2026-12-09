def cache_aside_get(cache, db, key, now, ttl):
    if key in cache:
        value, expires_at = cache[key]
        if now < expires_at:
            return value, True
    if key in db:
        value = db[key]
        cache[key] = (value, now + ttl)
        return value, False
    cache.pop(key, None)
    return None, False


def write_through(cache, db, key, value, now, ttl):
    db[key] = value
    cache[key] = (value, now + ttl)
    return value


def parse_cache_control(header):
    tokens = [part.strip().lower() for part in header.split(",") if part.strip()]
    no_store = "no-store" in tokens
    is_private = "private" in tokens
    max_age = 0
    for token in tokens:
        if token.startswith("max-age="):
            raw = token.split("=", 1)[1]
            if raw.isdigit():
                max_age = int(raw)
    cacheable = (not no_store) and (not is_private) and max_age > 0
    return {"cacheable_by_cdn": cacheable, "max_age": max_age}
