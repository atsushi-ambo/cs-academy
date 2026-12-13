def acquire_lock(lock_table, tx_id, key, mode):
    new_table = {k: dict(v) for k, v in lock_table.items()}
    holders = new_table.get(key, {})
    others = {tx: m for tx, m in holders.items() if tx != tx_id}
    if mode == "S":
        if "X" in others.values():
            return False, new_table
        current = holders.get(tx_id)
        updated = dict(holders)
        updated[tx_id] = "X" if current == "X" else "S"
        new_table[key] = updated
        return True, new_table
    if mode == "X":
        if others:
            return False, new_table
        updated = dict(holders)
        updated[tx_id] = "X"
        new_table[key] = updated
        return True, new_table
    return False, new_table


def has_deadlock(wait_for):
    visiting = set()
    visited = set()

    def dfs(node):
        if node in visiting:
            return True
        if node in visited:
            return False
        visiting.add(node)
        for nxt in wait_for.get(node, []):
            if dfs(nxt):
                return True
        visiting.remove(node)
        visited.add(node)
        return False

    return any(dfs(node) for node in wait_for)


def ssi_should_abort(rw_edges):
    valid = [(u, v) for u, v in rw_edges if u != v]
    outgoing = {u for u, _ in valid}
    return any(v in outgoing for _, v in valid)
