def mvcc_read(versions, snapshot_txid, committed_txids):
    visible = [
        (txid, value)
        for txid, value in versions
        if txid <= snapshot_txid and txid in committed_txids
    ]
    if not visible:
        return None
    return max(visible, key=lambda pair: pair[0])[1]


def has_write_conflict(tx_writes, concurrent_commits):
    return any(not tx_writes.isdisjoint(other) for other in concurrent_commits)


def detect_write_skew(tx_a_reads, tx_a_writes, tx_b_reads, tx_b_writes):
    return (
        tx_a_writes.isdisjoint(tx_b_writes)
        and bool(tx_a_reads & tx_b_writes)
        and bool(tx_b_reads & tx_a_writes)
    )
