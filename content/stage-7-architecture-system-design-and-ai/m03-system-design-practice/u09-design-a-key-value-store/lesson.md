# Design a key-value store (quorums and vector clocks)

## Why this matters

Distributed key-value stores like Dynamo and Cassandra power shopping carts, session stores, and metadata layers that must stay available across machine and datacenter failures.

## Quorum read with read repair

```text
Client --> Coordinator --GET--> Replica 0 (v3, "blue")
                       --GET--> Replica 1 (v2, "red")   <-- stale!
                       --GET--> Replica 2 (v3, "blue")
Coordinator returns "blue" (v3) and asynchronously repairs Replica 1.
```

## Key design decisions

- **Tunable N, W, R**: `W + R > N` gives strong consistency; `W=1, R=1` favors lowest latency and highest availability.
- **Vector clocks**: Track causal history across nodes without trusting wall-clock timestamps, surfacing true concurrent conflicts instead of silently dropping writes.
- **Sloppy quorum & hinted handoff**: Preserve write availability during temporary outages by buffering writes on healthy neighbors.
- **Anti-entropy**: Background Merkle tree comparisons repair cold keys that are rarely read.

## Common mistakes

- Relying on Last-Write-Wins (LWW) with unsynchronized server clocks when silent data loss is unacceptable.
- Assuming `W + R > N` prevents all anomalies during sloppy quorums or network partitions.
- Mutating shared vector clock dicts in place across versions.

## Summary

Combine consistent hashing for partitioning, `W + R > N` quorums for consistency, vector clocks for conflict detection, and read repair plus Merkle trees for healing stale replicas.

### Model answer

In a replicated key-value store with N copies, requiring W + R > N guarantees that any read quorum of R nodes overlaps with the W nodes that acknowledged the latest write. Because wall clocks drift across servers, vector clocks track per-node causal counters to tell whether one version supersedes another or whether two writes happened concurrently. When a quorum read discovers older versions on responding nodes, the coordinator returns the newest value and triggers read repair to bring stale replicas up to date.
