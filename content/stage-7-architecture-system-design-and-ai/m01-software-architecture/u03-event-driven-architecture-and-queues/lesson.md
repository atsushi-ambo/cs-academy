# Event-driven architecture and queues

## Why this matters

Queues and pub/sub topics decouple producers from consumers so traffic bursts and temporary outages do not take down your entire system. To make asynchronous pipelines reliable in production, you need backpressure, idempotency keys, capped retries, and dead-letter queues.

## Consumer pipeline with retries and DLQ

```text
producer --> [ bounded queue ] --> consumer --(ok)--> processed
                    |                 |
               (full: reject)    (max retries)
                                      v
                              [ dead-letter queue ]
```

A bounded queue protects memory via backpressure, while a DLQ prevents poison messages from stalling healthy work.

## Example

```python
seen = set()
charged = 0
for event in [{"key": "ord-1", "amount": 50}, {"key": "ord-1", "amount": 50}]:
    if event["key"] not in seen:
        seen.add(event["key"])
        charged += event["amount"]
print(charged)
```

This prints `50` even though `ord-1` was delivered twice.

## Common mistakes

- Using unbounded queues that grow until out-of-memory crashes during traffic spikes.
- Assuming a queue delivers every message exactly once and double-charging on redelivery.
- Retrying poison messages forever instead of capping attempts and moving them to a DLQ.

## At work

Payment processors, email workers, and webhook pipelines combine bounded queues, idempotency keys stored in a database, capped exponential backoff, and DLQ alerts so engineers can inspect and replay failed jobs safely.

## Summary

Use pub/sub for fan-out and queues for work sharing, cap queue size for backpressure, guard handlers with idempotency keys, and route exhausted failures to a DLQ.

### Model answer

Because network failures can drop acknowledgments, at-least-once delivery may deliver the same message more than once, so consumers track idempotency keys to avoid duplicate charges or writes. When a poison message fails every retry attempt, moving it to a dead-letter queue isolates the failure for inspection so healthy messages continue flowing through the main queue.
