# Architecture characteristics (the -ilities)

## Why this matters

Users judge a system not only by its features, but by whether it is up, fast, and resilient under load. Quantifying availability, tail latency, error budgets, and fault tolerance turns vague debates into clear engineering trade-offs.

## Series vs parallel availability

```text
Series (SPOF):   [ API 0.99 ] ---> [ DB 0.99 ]   => 0.99 * 0.99 = 0.9801

Parallel:        +---> [ Node A 0.99 ] ---+
                 |                        |      => 1 - (0.01 * 0.01) = 0.9999
                 +---> [ Node B 0.99 ] ---+
```

Every required dependency in series lowers overall availability. Putting independent replicas in parallel removes single points of failure.

## Example

```python
import math

latencies_ms = [12, 15, 11, 14, 13, 12, 16, 11, 13, 420]
ordered = sorted(latencies_ms)
p50 = ordered[math.ceil(0.50 * len(ordered)) - 1]
p99 = ordered[math.ceil(0.99 * len(ordered)) - 1]
print(p50, p99)
```

This prints `13 420`. The median looks healthy while p99 exposes the slow spike.

## Common mistakes

- Adding failure probabilities instead of multiplying them for independent parallel replicas.
- Monitoring only average latency and missing p99 tail spikes.
- Retrying aggressively at every layer without a circuit breaker or retry budget.

## At work

Teams define an SLA (for example `99.9%` monthly uptime), compute the error budget (`43.2` minutes), and use p95/p99 latency plus circuit breakers to protect critical paths when a downstream service slows down.

## Summary

Model dependencies in series and parallel, measure tail percentiles rather than averages, budget downtime explicitly, and shed load early with circuit breakers.

### Model answer

Chaining synchronous services in series multiplies their availability down, and layered retries can multiply traffic during an outage and worsen tail latency. A circuit breaker tracks consecutive failures and opens at a threshold to short-circuit requests, protecting the struggling dependency while preserving the remaining error budget.
