def lookup_record(zone, name, kind):
    if name not in zone:
        return "NXDOMAIN", None
    records = zone[name]
    if kind not in records:
        return "NODATA", None
    return "ANSWER", records[kind]


def cache_answer(cache, name, kind, now):
    key = (name, kind)
    if key not in cache:
        return None
    value, expiry = cache[key]
    if now < expiry:
        return value
    return None


def resolve_alias(aliases, addresses, name, max_jumps):
    for jumps in range(max_jumps + 1):
        if name in addresses:
            return addresses[name]
        if jumps == max_jumps or name not in aliases:
            return None
        name = aliases[name]
