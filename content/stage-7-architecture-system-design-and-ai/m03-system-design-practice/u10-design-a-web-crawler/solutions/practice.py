def bloom_positions(item, size, num_hashes):
    import hashlib

    if (
        not isinstance(item, str)
        or not item
        or type(size) is not int
        or size <= 0
        or type(num_hashes) is not int
        or num_hashes < 1
    ):
        raise ValueError("Invalid Bloom filter parameters")
    return [
        int(hashlib.sha256(f"{i}:{item}".encode("utf-8")).hexdigest(), 16) % size
        for i in range(num_hashes)
    ]


def bloom_add_and_check(bits, item, num_hashes):
    import hashlib

    if (
        not bits
        or not isinstance(item, str)
        or not item
        or type(num_hashes) is not int
        or num_hashes < 1
    ):
        raise ValueError("Invalid Bloom filter parameters")
    size = len(bits)
    positions = [
        int(hashlib.sha256(f"{i}:{item}".encode("utf-8")).hexdigest(), 16) % size
        for i in range(num_hashes)
    ]
    if all(bits[p] == 1 for p in positions):
        return True
    for p in positions:
        bits[p] = 1
    return False


def pick_polite_url(host_queues, last_fetch, now, delay_sec):
    for host in sorted(host_queues):
        queue = host_queues[host]
        if not queue:
            continue
        if host not in last_fetch or now - last_fetch[host] >= delay_sec:
            url = queue.pop(0)
            last_fetch[host] = now
            return (host, url)
    return None
