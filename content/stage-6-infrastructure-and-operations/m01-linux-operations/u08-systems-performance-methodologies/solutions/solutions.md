# Solutions

## `triage_use_metrics`

Checking `errors > 0`, `saturation > 0`, and `utilization >= 0.85` per resource surfaces active hardware or OS bottlenecks and ranks resources with multiple simultaneous symptoms first. For `r` resources, sorting takes O(r log r) time and O(r) space.

## `summarize_red_window`

Sorting request latencies once lets nearest-rank percentiles (`ceil((p / 100) * n) - 1`) compute `p95_ms` and `p99_ms` alongside `error_rate` and `mean_ms`. For `n` requests, time is O(n log n) and extra space is O(n).

## `simulate_mm_queue_backlog`

Tracking `backlog = backlog + arrivals - min(backlog + arrivals, service_capacity)` per tick models how bursts accumulate queueing delay even when average arrival rate sits near capacity. For `t` ticks, time and extra space are O(t).

## Next practice

- Add Little's Law concurrency estimation (`rate * mean_latency_s`) to `summarize_red_window`
- Weight USE triage scores so `"errors"` outranks `"high_utilization"`
- Compute per-tick queueing wait time in `simulate_mm_queue_backlog`
