# Stream processing, event sourcing, CQRS, and idempotency

## Why this matters

Modern payment systems, analytics pipelines, and real-time dashboards process unbounded streams of events across unreliable networks.
Combining event-time windowing, event sourcing with CQRS projections, and idempotent consumers lets you replay history safely and guarantee zero double-charges even when messages are retried.

## Event sourcing + CQRS + idempotency flow

```text
Command -> Validate -> Append immutable event (event_id) -> Partitioned Log
                                                              |-> Projection A (Account balances, dedup by event_id)
                                                              \-> Projection B (Event-time tumbling window metrics)
```

- **Event time** makes windowed aggregations deterministic across replays and network delays.
- **Event sourcing + CQRS** decouples immutable writes from specialized read views.
- **At-least-once + idempotency** turns unavoidable network retries into effectively-once processing.

## Example

```python
def apply_idempotent_payments(balances, processed_ids, events):
    new_bal = dict(balances)
    new_seen = set(processed_ids)
    for ev in events:
        eid = ev["event_id"]
        if eid not in new_seen:
            acct = ev["account"]
            new_bal[acct] = new_bal.get(acct, 0) + ev["delta"]
            new_seen.add(eid)
    return new_bal, new_seen

bal, seen = apply_idempotent_payments(
    {"u1": 100}, set(), [{"event_id": "p1", "account": "u1", "delta": -25}] * 2
)
print(bal, len(seen))
```

This prints `{'u1': 75} 1`: even though `"p1"` arrived twice, the account is charged only once.

## Common mistakes

- Bucketing stream metrics by server `processing_time` instead of `event_time`, which creates fake spikes whenever a consumer catches up after a restart.
- Treating Kafka's at-least-once delivery as if duplicates never happen, leading to double-counted revenue or double-charged customers.
- Storing `processed_ids` in memory only (losing deduplication state on crash) instead of committing it atomically with the state update.

## At work

- Pass client-generated idempotency keys (like Stripe's `Idempotency-Key` header) all the way into a unique database constraint alongside the ledger write.
- Use event-time watermarks with a bounded allowed-lateness window and route late stragglers to a dead-letter or correction stream.
- Rebuild CQRS read models from scratch into a new table/index and swap pointers when deploying schema or business-logic changes.

## Summary

Event-time tumbling windows keep stream analytics deterministic, event sourcing with CQRS separates immutable writes from rebuildable read views, and idempotent deduplication turns at-least-once delivery into effectively-once processing.

### Model answer

Stream processors should bucket tumbling windows by event time (using watermarks to bound late arrivals) so delayed or replayed events land in the window when they actually occurred. Event sourcing persists an immutable log of domain events as the source of truth, and CQRS derives separate read-optimized views by folding that log. Finally, because networks cannot guarantee exact-once delivery, systems pair at-least-once retries with idempotent deduplication keys to achieve effectively-once state updates.
