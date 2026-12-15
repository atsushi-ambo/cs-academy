# Serializability: 2PL and Serializable Snapshot Isolation

## Why this matters

When business invariants span multiple rows—such as accounting ledgers, inventory reservations, or on-call rotations—snapshot isolation alone permits write skew.
Understanding Two-Phase Locking (2PL) and Serializable Snapshot Isolation (SSI) helps you choose the right concurrency control strategy and handle deadlocks or serialization retries cleanly.

## Pessimistic 2PL vs Optimistic SSI

```text
2PL (pessimistic):  T1 acquires S(x), T2 waits for X(x) -> blocks up front, may deadlock
SSI (optimistic):   T1 reads x, T2 writes x (rw-edge T1 -> T2) -> runs non-blocking, aborts if T1 -> T2 -> T3
```

- **2PL** prevents anomalies before they happen via shared/exclusive locks, using a wait-for graph to detect and break deadlocks.
- **SSI** lets transactions execute against MVCC snapshots without blocking, then checks for two consecutive rw-antidependency edges (`T1 -> T2 -> T3`) and aborts a participant to preserve serializability.

## Example

```python
rw_edges = [("T1", "T2"), ("T2", "T3")]
out_nodes = {u for u, v in rw_edges if u != v}
dangerous = any(v in out_nodes for u, v in rw_edges if u != v)
print(dangerous)
```

This prints `True`: `T2` has both an incoming rw-antidependency (`T1 -> T2`) and an outgoing one (`T2 -> T3`), forming the dangerous structure SSI flags.

## Common mistakes

- Treating a DAG convergence (`T1 -> T3` and `T2 -> T3`) as a deadlock cycle because of a single `visited` set instead of tracking the active DFS path.
- Enabling `SERIALIZABLE` in PostgreSQL without implementing application-level retry loops for `40001` serialization failures.
- Holding long-running analytical transactions open under 2PL or SSI, causing lock queues or excessive false-positive aborts.

## At work

- Keep `SERIALIZABLE` transactions short and focused to minimize rw-antidependency overlap and retries.
- Always acquire locks in a consistent key order when writing explicit locking code to avoid deadlocks.
- Monitor deadlock rates and `40001` retry metrics in production dashboards.

## Summary

2PL enforces serializability via pessimistic shared/exclusive locks and deadlock detection, while SSI enforces serializability optimistically over MVCC by detecting consecutive rw-antidependency edges and retrying aborted transactions.

### Model answer

Two-Phase Locking (2PL) enforces serializability pessimistically by requiring shared locks for reads and exclusive locks for writes, which prevents anomalies up front but causes readers and writers to block each other and can trigger deadlocks. Serializable Snapshot Isolation (SSI) builds optimistically on MVCC so reads never block writes, tracking rw-antidependency chains and aborting transactions that form a dangerous structure. SSI delivers better read latency and throughput under moderate contention if clients retry aborts, while 2PL can avoid repeated wasted retries on heavily contended hot rows.
