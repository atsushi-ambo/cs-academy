# Design a distributed task scheduler

## Why this matters

Applications rely on millions of delayed and recurring jobs: sending trial-expiry emails, generating nightly invoices, or cleaning up stale sessions. A single cron daemon cannot survive host crashes or scale across thousands of concurrent tasks. A distributed task scheduler must trigger jobs on time, avoid duplicate runs when healthy, recover silently when workers crash, and isolate poison tasks.

## Two-level scheduler architecture

```text
Schedule DB (cron / interval definitions)
       |
       v  (poll upcoming window)
Dispatch Queue (partitioned by due_ts / shard) --> Worker Pool (acquire lease + heartbeat)
                                                         |
                                       [fail < max] -----+----- [fail >= max]
                                            v                          v
                                 Retry (backoff + jitter)     Dead-Letter Queue (DLQ)
```

## Key design decisions

- **Two-level scheduling**: Keeping long-term **cron expression** schedules in durable storage while pushing only near-term due tasks into a partitioned dispatch queue keeps the hot queue small and fast.
- **Skip missed ticks safely**: When a scheduler recovers from downtime, running every missed interval back-to-back causes a catch-up stampede; computing the next grid-aligned tick strictly after `now_ts` avoids overloading downstream services.
- **Worker leases and heartbeats**: Instead of holding an unbounded lock, a worker claims a **worker lease** (`lease_until = now_ts + lease_sec`) and renews it via **heartbeat**. If the worker crashes, another worker reclaims the job once `lease_until <= now_ts`.
- **At-least-once + idempotent workers**: A slow garbage-collection pause can let a lease expire while the original worker is still finishing. Designing **idempotent workers** guarantees that occasional duplicate execution produces no corrupt side effects.
- **Capped exponential backoff and DLQ**: Retrying failures with `min(max_delay, base * 2^(attempt - 1))` plus random **jitter** spreads retry spikes, while routing tasks that hit `max_attempts` to a **dead-letter queue (DLQ)** prevents infinite retry loops.

## Common mistakes

- Polling the entire multi-million-row task database with `SELECT * ORDER BY next_run` every second.
- Releasing locks only on graceful shutdown (leaving tasks stuck forever after `SIGKILL`).
- Retrying failed jobs immediately in a tight loop without backoff, jitter, or a DLQ cap.

## Summary

Separate durable schedules from due-task dispatch queues, coordinate workers with expiring leases and idempotent handlers, and bound failure retries with capped exponential backoff, jitter, and a DLQ.

### Model answer

A distributed task scheduler uses a two-level design where durable schedule metadata feeds upcoming due jobs into partitioned dispatch queues. Workers acquire time-bounded leases and send heartbeats so crashed workers' tasks are automatically reclaimed once their lease expires, while idempotent task handlers make at-least-once redelivery safe. Failed executions retry using capped exponential backoff with jitter and move to a dead-letter queue once they reach the maximum attempt limit.
