def cache_aside_get(cache, db, key, now, ttl):
    raise NotImplementedError


def write_through(cache, db, key, value, now, ttl):
    raise NotImplementedError


def parse_cache_control(header):
    raise NotImplementedError
