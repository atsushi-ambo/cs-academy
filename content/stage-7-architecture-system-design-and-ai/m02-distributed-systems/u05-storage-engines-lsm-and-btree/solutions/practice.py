def lookup_lsm(memtable, sstables, key):
    if key in memtable:
        return memtable[key]
    for table in sstables:
        if key in table:
            return table[key]
    return None


def compact_sstables(newer, older, drop_tombstones=False):
    merged = {}
    for k, v in older:
        merged[k] = v
    for k, v in newer:
        merged[k] = v
    items = sorted(merged.items())
    if drop_tombstones:
        return [(k, v) for k, v in items if v is not None]
    return items


def btree_search_leaf(keys, children, target):
    import bisect

    return children[bisect.bisect_right(keys, target)]
