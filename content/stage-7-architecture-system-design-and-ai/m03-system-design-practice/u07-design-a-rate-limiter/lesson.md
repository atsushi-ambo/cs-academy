# Design a distributed rate limiter

## Why this matters

Rate limiters protect APIs from accidental retry storms, scraping, and denial-of-service spikes while enforcing fair usage across tiers.

## Request flow

```text
Client --> API Gateway (Rate Limiter Middleware) --> Redis (Atomic Lua Script)
                     |
           allow --> Upstream Service (200 + X-RateLimit-* headers)
           deny  --> 429 Too Many Requests + Retry-After
```

## Key design decisions

- **Token bucket**: O(1) state (`tokens`, `last_refill`), supports controlled bursts, lazily refills on demand without background timers.
- **Fixed window counter**: Simple and cheap, but vulnerable to 2x boundary bursts.
- **Sliding window log**: Exact enforcement with no boundary bursts, higher memory per active client.
- **Atomicity**: Running check-and-decrement in a single Redis Lua script eliminates race conditions across concurrent gateway nodes.

## Common mistakes

- Keeping counters in each web server's local memory instead of a shared store.
- Doing separate Redis `GET` and `SET` calls without Lua or transactions, letting parallel requests bypass the limit.
- Failing to handle clock skew (`elapsed = max(0.0, now - last_refill)`).

## Summary

Pick token bucket for burst-friendly O(1) memory limits or sliding window for strict accuracy, centralize state in Redis with atomic scripts, and return clear HTTP 429 headers.

### Model answer

A token bucket tracks only two numbers per client, using O(1) memory while allowing short bursts up to bucket capacity. A sliding window log records every recent timestamp to eliminate boundary bursts completely, though it uses O(limit) memory per client. Across multiple API gateways, storing counters in a shared Redis cluster with atomic Lua scripts ensures consistent quotas and prevents concurrent read-modify-write race conditions.
