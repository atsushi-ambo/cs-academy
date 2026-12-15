# Batch processing, event logs, and Change Data Capture (CDC)

## Why this matters

Real products rarely live in a single database: you have PostgreSQL for transactions, Elasticsearch for search, Redis for caches, and a warehouse for analytics.
Understanding immutable batch pipelines, partitioned event logs, and Change Data Capture (CDC) lets you keep all those derived systems synchronized without fragile dual writes.

## CDC pipeline architecture

```text
App -> Primary DB (system of record) -> WAL / binlog -> CDC connector -> Partitioned Log (Kafka)
                                                                          |-> Search index (offset 104)
                                                                          |-> Cache (offset 104)
                                                                          \-> Warehouse (offset 90)
```

Because every change passes through one ordered log per key partition, downstream consumers apply updates in the exact same order and can replay from an earlier offset whenever bugs are fixed.

## Example

```python
state = {"p1": "draft"}
events = [
    {"op": "u", "key": "p1", "after": "published"},
    {"op": "c", "key": "p2", "after": "draft"},
    {"op": "d", "key": "p1", "after": None},
]
for ev in events:
    if ev["op"] in ("c", "u"):
        state[ev["key"]] = ev["after"]
    elif ev["op"] == "d":
        state.pop(ev["key"], None)
print(state)
```

This prints `{'p2': 'draft'}`. Replaying the same ordered CDC stream always reconstructs the exact same derived state.

## Common mistakes

- Updating PostgreSQL and Redis/Elasticsearch in two separate app calls (dual writes), which diverges under concurrency or partial failures.
- Partitioning a Kafka topic randomly instead of by entity key, which breaks per-entity ordering for updates and deletes.
- Assuming a CDC consumer will never see the same delete event twice (failing to use idempotent `pop(key, None)`).

## At work

- Use Debezium or the Transactional Outbox pattern to publish database changes reliably to Kafka.
- Keep batch pipelines (Spark, DuckDB, MapReduce) writing to new immutable output directories so retries never corrupt partial outputs.
- Track per-partition consumer lag as a primary SLO metric for derived views.

## Summary

Batch processing relies on immutable inputs for safe retries; partitioned event logs extend that replayability to low-latency streams; and CDC replaces fragile dual writes by streaming ordered changes from one system of record to all derived stores.

### Model answer

Application-level dual writes fail when concurrent requests arrive in different orders at the database and search index, or when one write succeeds and the other crashes, leaving the two stores permanently out of sync. Change Data Capture (CDC) avoids this by making one database the single system of record and streaming its committed inserts, updates, and deletes in order into a partitioned event log. Derived systems like search indexes, caches, and analytics warehouses independently consume that log at their own offsets and always converge to the same state.
