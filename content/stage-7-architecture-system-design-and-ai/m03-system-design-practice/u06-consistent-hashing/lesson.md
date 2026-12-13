# Consistent hashing and virtual nodes

## Why this matters

Distributed caches (Redis Cluster, Memcached) and partitioned databases (Cassandra, DynamoDB) must route keys to nodes without reshuffling the entire dataset every time a machine scales up or fails.

## How the hash ring works

```text
          0 / 360
        /         \
   n3#0             n1#0
   |                   |
   |     key -> 140 ---+---> clockwise to n2#0 (180)
   |                   |
   n2#1             n2#0
        \         /
            180
```

## Key design decisions

- **Consistent hashing vs modulo**: Modulo `hash(k) % N` remaps most keys when `N` changes; a hash ring remaps only `~1/N` of keys.
- **Virtual nodes (vnodes)**: Mapping each physical server to 100–200 virtual points shrinks load variance and prevents cascading overload when a single node fails.
- **Heterogeneous hardware**: A server with 2x RAM can be given 2x virtual nodes.
- **Deterministic hashing**: Always use a deterministic hash like SHA-256 or MD5 rather than Python's salted `hash()`, which changes on every process restart.

## Common mistakes

- Using Python's built-in `hash()`, which is randomized per process (`PYTHONHASHSEED`).
- Forgetting to wrap around to index `0` when a key's hash exceeds the largest server position.
- Using too few virtual nodes (e.g., 1 per server), leading to severe skew.

## Summary

Hash servers and keys deterministically onto a ring, use binary search with wrap-around for O(log M) routing, and add virtual nodes to balance load.

### Model answer

Modulo hashing remaps nearly every key whenever a server is added or removed, causing cache storms. Consistent hashing places keys and servers on a ring so only about 1/N of keys shift when topology changes. Adding virtual nodes places each physical server at many points around the ring, which evens out key distribution and spreads a failed node's traffic across all remaining servers.
