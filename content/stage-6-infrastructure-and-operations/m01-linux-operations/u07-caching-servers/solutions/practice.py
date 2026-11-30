def cache_ttl(cache, key, now):
    entry = cache.get(key)
    if entry is None:
        return -2
    price, deadline = entry
    if deadline is None:
        return -1
    if now >= deadline:
        return -2
    return deadline - now


def fetch_price(origin, cache, key, now, lifetime):
    entry = cache.get(key)
    if entry is not None:
        price, deadline = entry
        if deadline is None or now < deadline:
            return price, "cache"
    if key not in origin:
        cache.pop(key, None)
        return None, "missing"
    price = origin[key]
    cache[key] = price, now + lifetime
    return price, "origin"


def change_price(origin, cache, key, new_price):
    origin[key] = new_price
    cache.pop(key, None)
