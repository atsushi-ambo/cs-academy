# Partitioning and sharding

## Why this matters

When a dataset grows beyond the storage or write throughput of one server, partitioning divides keys across multiple shards.
Choosing the wrong partitioning scheme leads to hot spots or painful cluster resizes.

## Consistent hashing ring

```text
          pos 0 / 100
             (wrap)
        /              \
  pos 80: node-c    pos 10: node-a
        \              /
          pos 40: node-b
```

A key at position 95 walks clockwise past 0 and lands on `node-a` at position 10.
Adding a new node at position 60 only takes keys in `(40, 60]` from `node-c`, leaving the rest of the ring untouched.

## Example

```python
ring = [(10, "node-a"), (40, "node-b"), (80, "node-c")]
def lookup(pos):
    for node_pos, node in ring:
        if node_pos >= pos:
            return node
    return ring[0][1]

print(lookup(35), lookup(95))
```

This prints `node-b node-a`.

## Common mistakes

- Using range partitioning on monotonically increasing timestamps, sending 100% of new writes to the last shard.
- Using `hash(key) % N` in a cluster that scales dynamically, causing massive rebalancing storms.
- Forgetting to sort the hash ring or forgetting to wrap around when `key_pos` exceeds the largest node position.

## At work

- Use virtual nodes (for example, 100-200 per physical server) to keep shard sizes balanced.
- Watch for celebrity keys (one popular user or tenant) that can still create a hot spot even with hash partitioning.
- Measure rebalance movement on synthetic keys before rolling out a new sharding scheme.

## Summary

Range partitioning supports range scans but risks hot spots; hash partitioning spreads load evenly; consistent hashing with virtual nodes minimizes key movement while keeping shard load balanced.

### Model answer

With hash modulo N, adding a single shard changes the remainder for most keys and forces massive data movement during rebalancing. A consistent hashing ring places nodes and keys on a circle and assigns each key to the next node clockwise, so adding a node only moves roughly 1/N of the keys. Virtual nodes give each physical server multiple ring positions, smoothing out uneven key distribution.
