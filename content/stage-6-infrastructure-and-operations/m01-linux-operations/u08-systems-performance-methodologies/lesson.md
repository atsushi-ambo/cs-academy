# Systems performance methodologies: USE, RED, and tail latency

## Why this matters

Guessing at performance bottlenecks wastes incident response time, while relying on mean latency hides slow outliers affecting real users. Structured checklists (USE for infrastructure resources, RED for services) and tail-latency math pinpoint where time is actually spent.

## USE vs RED and tail amplification

```text
Resources (CPU, RAM, Disk, NIC) ---> USE: Utilization, Saturation, Errors
Services  (APIs, Workers)       ---> RED: Rate, Errors, Duration (p50, p95, p99)

Parallel fan-out (N shards):
client -> [ shard 1 | shard 2 | ... | shard N ] -> slowest shard sets total latency!
```

Even if each shard hits a slow tail only 1% of the time, fanning out to 20 shards means `1 - 0.99**20 ≈ 18.2%` of top-level requests experience that tail latency.

## Example

```python
latencies = [10] * 99 + [1000]
mean_ms = sum(latencies) / len(latencies)
p99_ms = sorted(latencies)[98]
print(round(mean_ms, 1), p99_ms)
```

Mean latency looks calm (`19.9` ms), while `p99` exposes a `1000` ms spike.

## Common mistakes

- Reporting only average (mean) latency, which masks p95/p99 spikes and SLO violations.
- Looking only at utilization and ignoring saturation (run-queue depth or disk queue length), where latency climbs sharply before 100% utilization.
- Ignoring Little's Law (`L = lambda * W`), where rising response time `W` silently fills connection pools even when request rate `lambda` stays flat.

## At work

On-call engineers check RED dashboards (`p99` duration, error rate, request rate) to spot which service degraded, then apply USE checks (CPU run-queue saturation, disk I/O queue, NIC drops) on the underlying hosts.

## Summary

Use USE for host resources and RED for request services, track p95/p99 rather than averages, and account for tail amplification and Little's Law under load.

### Model answer

The USE method inspects Utilization, Saturation, and Errors for physical or kernel resources (CPU, memory, disk, network), whereas the RED method tracks Rate, Errors, and Duration (including p95/p99 percentiles) for request-handling services. Under parallel fan-out to N backends, the slowest backend dictates total response time, so even a tiny per-call tail probability compounds via `1 - (1 - p)^N` into frequent p99 slowdowns for users.
