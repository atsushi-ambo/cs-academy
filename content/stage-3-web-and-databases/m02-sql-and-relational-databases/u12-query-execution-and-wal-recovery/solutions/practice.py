def hash_join(left_rows, right_rows, left_key, right_key):
    """Perform an inner equi-join using a hash table built on `left_rows`."""
    buckets = {}
    for row in left_rows:
        buckets.setdefault(row[left_key], []).append(row)
    result = []
    for rrow in right_rows:
        for lrow in buckets.get(rrow[right_key], []):
            result.append({**lrow, **rrow})
    return result


def sort_merge_join(left_pairs, right_pairs):
    """Perform an inner equi-join on lists of `(key, val)` pairs via sort-merge."""
    left = sorted(left_pairs, key=lambda pair: pair[0])
    right = sorted(right_pairs, key=lambda pair: pair[0])
    i = 0
    j = 0
    out = []
    while i < len(left) and j < len(right):
        lk = left[i][0]
        rk = right[j][0]
        if lk < rk:
            i += 1
        elif lk > rk:
            j += 1
        else:
            i_end = i
            while i_end < len(left) and left[i_end][0] == lk:
                i_end += 1
            j_end = j
            while j_end < len(right) and right[j_end][0] == rk:
                j_end += 1
            for _, lv in left[i:i_end]:
                for _, rv in right[j:j_end]:
                    out.append((lk, lv, rv))
            i = i_end
            j = j_end
    return sorted(out)


def wal_recover(records):
    """Recover key-value state from a simplified ARIES-style WAL log."""
    committed = {rec["tx"] for rec in records if rec["type"] == "COMMIT"}
    state = {}
    for rec in records:
        if rec["type"] == "UPDATE":
            if rec["after"] is None:
                state.pop(rec["key"], None)
            else:
                state[rec["key"]] = rec["after"]
    for rec in reversed(records):
        if rec["type"] == "UPDATE" and rec["tx"] not in committed:
            if rec["before"] is None:
                state.pop(rec["key"], None)
            else:
                state[rec["key"]] = rec["before"]
    return state
