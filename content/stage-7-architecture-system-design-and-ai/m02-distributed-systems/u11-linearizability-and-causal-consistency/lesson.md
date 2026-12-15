# Linearizability, causal consistency, and total order broadcast

## Why this matters

"Eventual consistency" is too vague for engineering specs, while linearizability everywhere is too slow and fragile across regions.
Knowing the spectrum from causal consistency to linearizability and total order broadcast lets you pick the cheapest consistency model that still satisfies your product's invariants.

## Ordering spectrum

```text
Causal consistency:    A -> B preserved; concurrent C || D may differ across replicas
Total order broadcast: All replicas deliver [msg1, msg2, msg3, ...] in identical order
Linearizability:       Global real-time single-copy view (blocks minority on partition)
```

- **Vector clocks** capture partial causal order and identify concurrent updates.
- **Total order broadcast** assigns a single gap-free sequence across all replicas, forming the log for state machine replication.

## Example

```python
def vc_happens_before(vc_a, vc_b):
    keys = set(vc_a) | set(vc_b)
    return all(vc_a.get(k, 0) <= vc_b.get(k, 0) for k in keys) and any(
        vc_a.get(k, 0) < vc_b.get(k, 0) for k in keys
    )

print(vc_happens_before({"n1": 1}, {"n1": 1, "n2": 1}))
```

This prints `True`: `vc_a` is `<=` `vc_b` on every node and strictly smaller on `n2`.

## Common mistakes

- Confusing **serializability** (isolation of multi-object transactions) with **linearizability** (real-time recency guarantee on a single register).
- Checking only `all(a[k] <= b[k])` for happens-before, which falsely marks equal clocks as strictly ordered.
- Delivering sequence `k + 1` in total order broadcast before sequence `k` arrives, causing replicas to diverge.

## At work

- Use linearizable coordination services (etcd, ZooKeeper, Raft) for leader election, uniqueness constraints, and distributed locks—not for bulk user traffic.
- Use causal consistency (or session tokens) for social feeds, comments, and multi-region collaborative apps where availability matters.
- Build replicated services as deterministic state machines driven by a total-order log.

## Summary

Linearizability provides a single-copy real-time guarantee at the cost of partition availability, causal consistency preserves cause-and-effect with vector clocks while staying available, and total order broadcast delivers a single gap-free message sequence to all replicas.

### Model answer

Linearizability gives clients the illusion of a single up-to-date copy in real time, which requires rejecting requests on a partitioned minority. Causal consistency is weaker and stays available during partitions, guaranteeing only that causally dependent events (such as a question and its reply, tracked with vector clocks) are seen in order while concurrent events may appear in any order. Total order broadcast guarantees that all nodes deliver the exact same sequence of messages without gaps, which directly enables state machine replication.
