# Design a notification system (retries, DLQs, deduplication)

## Why this matters

Every modern product sends millions of transactional and promotional alerts across Push, SMS, and Email. Reliability means delivering fast without spamming duplicates or letting one failing provider take down the whole pipeline.

## Architecture

```text
Producers --> Notification Service (Dedupe + User Prefs)
                  |-- Push Queue  --> Push Workers  --> APNs / FCM  --\
                  |-- SMS Queue   --> SMS Workers   --> Twilio      ---+--> DLQ (permanent/exhausted)
                  \-- Email Queue --> Email Workers --> SES         --/
```

## Key design decisions

- **Channel isolation**: Separate queues and worker pools per channel prevent head-of-line blocking when one third-party vendor slows down.
- **Deduplication**: Store `event_id` in Redis with a TTL so at-least-once redeliveries do not double-notify users.
- **Capped exponential backoff + jitter**: Retry transient 5xx/timeout errors gently without triggering a thundering herd.
- **Dead Letter Queue (DLQ)**: Immediately sideline permanent 4xx errors and messages that exceed `max_attempts` for inspection and safe replay.

## Common mistakes

- Sending notifications synchronously inside an HTTP checkout request instead of via an async queue.
- Retrying permanent errors (invalid phone number, unsubscribed email) forever.
- Putting all channels in one shared queue where a slow SMS vendor blocks urgent 2FA push alerts.

## Summary

Validate opt-ins, deduplicate by event ID, isolate channels into separate queues, retry transient errors with capped exponential backoff, and park unrecoverable failures in a DLQ.

### Model answer

Per-channel queues isolate providers so an SMS outage or high latency cannot stall email or push deliveries. Because message queues deliver at least once, tracking event IDs in a deduplication store prevents users from receiving duplicate alerts. Workers use capped exponential backoff to give transiently overloaded providers time to recover, and route permanent errors or exhausted retries to a Dead Letter Queue so poison messages never block healthy traffic.
