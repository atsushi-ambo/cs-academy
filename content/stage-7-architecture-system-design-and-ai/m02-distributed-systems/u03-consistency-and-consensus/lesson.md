# Consistency and consensus (the idea)

## Why this matters

Distributed systems cannot rely on instant networks or synchronized wall clocks.
Quorums, logical clocks, and majority elections are the core building blocks behind databases like Cassandra, DynamoDB, etcd, and PostgreSQL HA clusters.

## Quorum overlap (`R + W > N`)

```text
Nodes: [ n1 ] [ n2 ] [ n3 ] [ n4 ] [ n5 ]   (N = 5)
Write: [ v2 ] [ v2 ] [ v2 ]                 (W = 3)
Read:                [ v2 ] [ v1 ] [ v1 ]   (R = 3)
                       ^
                 guaranteed overlap -> highest version is v2
```

Because `3 + 3 > 5`, at least one node in the read set has the latest version `v2`.

## Example

```python
responses = [(1, "old"), (2, "new"), (1, "old")]
version, value = max(responses, key=lambda item: item[0])
print(version, value)
```

This prints `2 new`.

## Common mistakes

- Setting `R + W == N` (such as `N = 4, R = 2, W = 2`) and assuming reads are always fresh.
- Trusting server wall clocks (`time.time()`) to order writes across different machines.
- Allowing `N // 2` votes (a tie) to elect a leader, which permits split-brain during a partition.

## At work

- Deploy consensus clusters (Raft/etcd/ZooKeeper) with 3 or 5 nodes—never 2 or 4—so a single crash cannot stall elections.
- Tune `R` and `W` based on workload: `W = 3, R = 1` favors fast reads; `W = 1, R = 3` favors fast writes (still strong when `N = 3`).
- Use logical clocks or version vectors whenever causal ordering matters across services.

## Summary

Under a network partition, CAP forces a choice between consistency and availability.
Quorums (`R + W > N`), Lamport clocks (`max(local, received) + 1`), and strict majorities (`N // 2 + 1`) give distributed systems mathematical guarantees without a global clock.

### Model answer

When R + W > N, any read quorum and write quorum must share at least one replica, so comparing version numbers lets the reader always find the latest write. Similarly, leader election requires strictly more than N / 2 votes because any two majorities overlap in at least one node. That overlap makes it impossible for two different candidates to win in the same term and cause split-brain.
