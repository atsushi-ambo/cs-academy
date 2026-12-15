def ring_position(label, ring_size=360):
    import hashlib

    if not isinstance(label, str) or not label or type(ring_size) is not int or ring_size <= 0:
        raise ValueError("Invalid label or ring_size")
    digest = hashlib.sha256(label.encode("utf-8")).hexdigest()
    return int(digest, 16) % ring_size


def build_ring(nodes, vnodes=3, ring_size=360):
    import hashlib

    if not nodes or type(vnodes) is not int or vnodes < 1 or type(ring_size) is not int or ring_size <= 0:
        raise ValueError("Invalid ring parameters")
    ring = []
    for node in nodes:
        for i in range(vnodes):
            label = f"{node}#{i}"
            pos = int(hashlib.sha256(label.encode("utf-8")).hexdigest(), 16) % ring_size
            ring.append((pos, node))
    ring.sort()
    return ring


def locate_node(ring, key, ring_size=360):
    import bisect
    import hashlib

    if not ring or not isinstance(key, str) or not key or type(ring_size) is not int or ring_size <= 0:
        raise ValueError("Invalid ring, key, or ring_size")
    positions = [pos for pos, _ in ring]
    key_pos = int(hashlib.sha256(key.encode("utf-8")).hexdigest(), 16) % ring_size
    idx = bisect.bisect_left(positions, key_pos) % len(ring)
    return ring[idx][1]
