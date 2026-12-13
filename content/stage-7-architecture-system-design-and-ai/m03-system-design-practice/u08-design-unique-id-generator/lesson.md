# Design a unique ID generator (Snowflake)

## Why this matters

Distributed databases, event logs, and message queues need globally unique, compact, roughly time-ordered IDs generated at millions of IDs per second without a single database bottleneck.

## 64-bit Snowflake layout

```text
| 0 (1b) | timestamp_ms - epoch (41b) | datacenter (5b) | machine (5b) | sequence (12b) |
  sign       ~69 years of ms              0..31             0..31          0..4095 / ms
```

## Key design decisions

- **64-bit integer vs 128-bit UUIDv4**: Half the index size and monotonic ordering preserves B-tree locality.
- **Zero coordination on the hot path**: Each worker owns a unique `(datacenter_id, machine_id)` pair assigned at startup (e.g., via ZooKeeper or etcd), so ID generation is pure local arithmetic.
- **Clock skew protection**: Never emit an ID if `now_ms < last_ms`; wait or fail loudly to guarantee uniqueness.
- **Rollover**: When `sequence` hits `4096` within one millisecond, spin/sleep until `now_ms > last_ms`.

## Common mistakes

- Using Unix epoch (1970) instead of a recent custom epoch, wasting over 50 years of the 41-bit window.
- Ignoring NTP backward jumps and accidentally duplicating IDs.
- Exposing raw Snowflake IDs to browsers without care when JavaScript `Number` only has 53 bits of safe integer precision (serialize as strings in JSON).

## Summary

Use a 64-bit bit-packed Snowflake layout for high-throughput, time-sortable distributed IDs, and always guard against clock rollback and 12-bit sequence overflow.

### Model answer

Snowflake IDs fit in 64-bit integers and place the millisecond timestamp in the highest bits, so new rows append sequentially to B-tree indexes instead of causing random page splits like 128-bit UUIDv4 keys. Each machine can generate up to 4,096 IDs per millisecond without network coordination. If NTP moves the clock backwards, the generator refuses to issue IDs or waits until time catches up, and if the 12-bit sequence overflows 4095, it waits for the next millisecond.
