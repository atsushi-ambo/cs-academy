# Distributed transactions (2PC) vs consensus (Raft)

## Why this matters

People often lump 2PC and Raft together as "distributed agreement," but they solve different problems with very different failure modes.
Knowing how 2PC blocks on coordinator crashes—and how Raft uses majority quorums and terms to stay fault-tolerant—explains why systems like CockroachDB and Spanner run 2PC *on top of* Raft-replicated coordinators!

## 2PC vs Raft at a glance

```text
2PC:  Coordinator --prepare--> [Shard A, Shard B] --unanimous YES--> COMMIT (blocks if coordinator dies!)
Raft: Leader (term T) --append--> Majority (> N/2) of replicas ----> COMMIT (elects new leader if leader dies)
```

- **2PC** coordinates an atomic all-or-nothing transaction across heterogeneous participants.
- **Raft** replicates one state machine across identical nodes so the cluster survives minority crashes without blocking.

## Example

```python
def raft_commit_index(match_indices, current_commit, log_terms, current_term):
    quorum = len(match_indices) // 2 + 1
    for n in range(len(log_terms) - 1, current_commit, -1):
        if log_terms[n] == current_term and sum(m >= n for m in match_indices) >= quorum:
            return n
    return current_commit

print(raft_commit_index([4, 3, 3, 1, 4], 1, [0, 1, 2, 3, 3], 3))
```

This prints `3`: entry 3 is from `current_term` (3) and replicated on 4 of 5 nodes (quorum = 3), which safely commits entries 2 and 3 together.

## Common mistakes

- Checking `votes >= N // 2` instead of `votes > N // 2`, allowing two 2-node groups in a 4-node cluster to both claim quorum.
- Comparing only `last_log_index` in Raft `RequestVote` while forgetting that a higher `last_log_term` always overrides a longer stale log.
- Using 2PC across external microservices over HTTP instead of Saga/outbox patterns when holding locks across failures is unacceptable.

## At work

- Deploy consensus clusters (etcd, Consul, Raft groups) with odd sizes (3 or 5 nodes) across separate failure domains (availability zones).
- Make a 2PC coordinator itself highly available by backing its transaction log with Raft or Paxos.
- Prefer idempotent asynchronous workflows (outbox + retries) over distributed 2PC locks across independent team services.

## Summary

2PC provides unanimous atomic commit across shards but blocks if its coordinator crashes; Raft uses monotonically increasing terms, up-to-date log voting, and majority quorums to remain available despite minority failures.

### Model answer

Two-Phase Commit (2PC) achieves atomic commit across multiple shards by requiring unanimous YES votes in a prepare phase before a single coordinator issues commit or abort. If the coordinator crashes after participants vote YES, those participants are stuck in doubt holding locks until the coordinator recovers. By contrast, Raft is a fault-tolerant consensus algorithm that uses monotonically increasing terms and majority quorums (> N/2) to elect a new leader and commit log entries even when a minority of nodes fail.
