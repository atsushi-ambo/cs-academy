def cache_ttl(cache, key, now):
    raise NotImplementedError


def fetch_price(origin, cache, key, now, lifetime):
    raise NotImplementedError


def change_price(origin, cache, key, new_price):
    raise NotImplementedError
