# Solutions

## `mvcc_read`

Filtering `versions` for `txid <= snapshot_txid` and `txid in committed_txids` enforces snapshot isolation without dirty reads.
Selecting `max(visible, key=lambda pair: pair[0])[1]` returns the newest visible version even if `versions` is unsorted.
For `v` versions, time is O(v) and space is O(v).

## `has_write_conflict`

Checking `not tx_writes.isdisjoint(other)` against each concurrently committed write set implements first-committer-wins.
For `c` concurrent commits with average write-set size `k`, time is O(c * min(|tx_writes|, k)) and extra space is O(1).

## `detect_write_skew`

Write skew occurs when two concurrent transactions write disjoint keys (`isdisjoint`), yet each modifies a key the other read (`tx_a_reads & tx_b_writes` and `tx_b_reads & tx_a_writes`).
Set operations run in O(|writes| + |reads|) average time.

## Next practice

- Add deletion tombstones (`deleted_txid`) to the MVCC version tuple
- Simulate garbage collection (vacuuming) of MVCC versions older than the oldest active snapshot
- Extend write-skew detection to cycles of 3 or more concurrent transactions
