# Solutions

## `series_availability`

Each component in series must be up for the request to succeed, so we multiply all rates after checking that the list is non-empty and every rate lies in `[0.0, 1.0]`.
For `n` components, time is O(n) and extra space is O(1).

## `percentile_latency`

`sorted(samples_ms)` creates a sorted copy without mutating the caller's list, and `math.ceil((pct / 100) * len(ordered)) - 1` selects the nearest-rank index.
For `n` samples, sorting takes O(n log n) time and O(n) space.

## `error_budget_minutes`

An SLA of `sla_percent` allows a downtime fraction of `1 - sla_percent / 100`. Multiplying by `window_minutes` yields the error budget in O(1) time and O(1) space.

## `simulate_circuit_breaker`

The loop tracks consecutive failures while the breaker is `"closed"`, resetting the streak on `"ok"`. Once the streak hits `failure_threshold`, the state switches to `"open"` and all subsequent events are counted as `"short_circuited"`.
For `n` events, this runs in O(n) time and O(1) extra space.

## Next practice

- Combine a series path with a parallel database pair
- Compare p95 and p99 across different traffic bursts
- Add a half-open probe state to the circuit breaker
