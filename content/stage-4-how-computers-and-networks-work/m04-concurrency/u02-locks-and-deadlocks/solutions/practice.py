def has_deadlock(holds, wants):
    waits_on = {}
    for tid, lock in wants.items():
        if lock in holds:
            waits_on[tid] = holds[lock]
    for start in waits_on:
        seen = set()
        curr = start
        while curr is not None:
            if curr in seen:
                return True
            seen.add(curr)
            curr = waits_on.get(curr)
    return False


def apply_transfers(balances, transfers):
    acc = dict(balances)
    statuses = []
    lock_log = []
    for src, dst, amount in transfers:
        pair = (src, dst) if src <= dst else (dst, src)
        lock_log.append(pair)
        if src != dst and amount > 0 and src in acc and dst in acc and acc[src] >= amount:
            acc[src] -= amount
            acc[dst] += amount
            statuses.append("ok")
        else:
            statuses.append("rejected")
    return acc, statuses, lock_log
