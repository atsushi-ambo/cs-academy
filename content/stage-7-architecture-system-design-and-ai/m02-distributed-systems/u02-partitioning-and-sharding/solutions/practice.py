def range_shard(key, boundaries):
    import bisect

    return bisect.bisect_right(boundaries, key)


def ring_lookup(ring, key_pos):
    if not ring:
        raise ValueError("empty ring")
    for pos, node_id in ring:
        if pos >= key_pos:
            return node_id
    return ring[0][1]


def rebalance_moves(old_map, new_map):
    return sum(1 for key, old_shard in old_map.items() if new_map[key] != old_shard)
