def is_strong_quorum(n, w, r):
    if not (type(n) is int and type(w) is int and type(r) is int):
        raise ValueError("n, w, r must be integers")
    if n < 1 or not (1 <= w <= n) or not (1 <= r <= n):
        raise ValueError("Invalid quorum bounds")
    return w + r > n


def compare_vector_clocks(vc_a, vc_b):
    keys = set(vc_a) | set(vc_b)
    a_less = False
    b_less = False
    for k in keys:
        va = vc_a.get(k, 0)
        vb = vc_b.get(k, 0)
        if va < vb:
            a_less = True
        elif vb < va:
            b_less = True
    if a_less and b_less:
        return "concurrent"
    if a_less:
        return "before"
    if b_less:
        return "after"
    return "equal"


def quorum_read(replicas, r):
    if type(r) is not int or r < 1:
        raise ValueError("r must be >= 1")
    responding = [(i, item[0], item[1]) for i, item in enumerate(replicas) if item is not None]
    if len(responding) < r:
        raise ValueError("Quorum not reached")
    best = max(responding, key=lambda entry: entry[1])
    max_ver = best[1]
    latest_val = best[2]
    repair_indices = [i for i, ver, _ in responding if ver < max_ver]
    return {"version": max_ver, "value": latest_val, "repair_indices": repair_indices}
