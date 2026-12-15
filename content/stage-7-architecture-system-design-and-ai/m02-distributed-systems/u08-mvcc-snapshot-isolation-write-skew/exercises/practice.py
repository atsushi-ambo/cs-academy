def mvcc_read(versions, snapshot_txid, committed_txids):
    raise NotImplementedError


def has_write_conflict(tx_writes, concurrent_commits):
    raise NotImplementedError


def detect_write_skew(tx_a_reads, tx_a_writes, tx_b_reads, tx_b_writes):
    raise NotImplementedError
