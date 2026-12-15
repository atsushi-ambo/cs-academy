# Resilience patterns: circuit breaker, bulkhead, and jittered retries

## Why this matters

When one downstream dependency slows down, callers that keep waiting or blindly retrying can exhaust all worker threads and turn a local hiccup into a full outage. Circuit breakers, bulkheads, and jittered retries keep failures contained so healthy parts of your system stay responsive.

## Circuit breaker state machine

```text
   failures >= threshold
[closed] -----------------> [open] (fail fast)
   ^                           |
   | probe ok                  | cooldown elapsed
   +------- [half_open] <------+
                 |
                 +--> probe fails --> [open]
```

While `open`, requests fail immediately without touching the struggling dependency. After the cooldown window, `half_open` lets a probe test whether the dependency recovered.

## Example

```python
cap = 8
base = 1
for attempt in range(4):
    upper = min(cap, base * (2 ** attempt))
    print(attempt, upper)
```

With full jitter, each client picks a random sleep inside `[0, upper]` so retries spread out instead of hitting the server in synchronized waves.

## Common mistakes

- Sharing one connection or thread pool across all dependencies, letting a slow billing API starve catalog reads.
- Retrying with deterministic exponential backoff only, creating a thundering herd right when a dependency restarts.
- Allowing unbounded retries during a prolonged outage instead of enforcing a retry budget.

## At work

API gateways and service clients pair tight timeouts with per-dependency bulkheads, circuit breakers, and jittered retries capped by a retry budget (for example, allowing at most 20% extra retry traffic) so partial failures degrade gracefully.

## Summary

Fail fast with circuit breakers, isolate pools with bulkheads, spread retries with full jitter, and cap total retry volume with a retry budget.

### Model answer

A circuit breaker stops calling a failing dependency once consecutive failures cross a threshold, failing fast until a cooldown probe succeeds in half-open state. Bulkheads partition worker or connection pools per dependency so saturation in one downstream service cannot starve unrelated features, while full-jitter retries and retry budgets spread out recovery traffic and prevent thundering herds.
