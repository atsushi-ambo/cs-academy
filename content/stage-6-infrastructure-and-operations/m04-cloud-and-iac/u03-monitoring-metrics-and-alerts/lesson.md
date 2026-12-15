# Monitoring, metrics, and alerts

## Why
You should learn about an outage from your monitoring before customers complain—without waking engineers up at 3 a.m. for brief, harmless spikes. Good observability measures user-facing symptoms and alerts only when problems persist.

## Golden Signals, SLOs, and alerts

```text
Four Golden Signals: Latency | Traffic | Errors | Saturation

SLI = good_requests / total_requests   (e.g. 9995 / 10000 = 0.9995)
SLO = 0.999  -->  Error budget = 1 - 0.999 = 0.001 (10 bad requests per 10,000)

Alert state machine (for = 3 consecutive samples >= threshold):
  below threshold           --> ok
  >= threshold (< 3 in row) --> pending
  >= threshold (>= 3 in row)--> firing
```

- **Percentiles (p95, p99)** reveal slow tail requests that an average hides.
- **Error budget** tells you how many failures you can tolerate in a window before freezing risky releases.
- **Pending duration (`for`)** filters out single-sample spikes so on-call engineers avoid **alert fatigue**.

## Example

```python
import math

latencies = [12, 15, 18, 20, 22, 25, 30, 45, 80, 500]
sorted_vals = sorted(latencies)
idx = math.ceil(0.95 * len(sorted_vals)) - 1
print(sorted_vals[idx])
```

Expected output:

```text
500
```

## Common mistakes
- Watching only average latency: one 2-second outlier among nineteen 20 ms requests looks like a 119 ms average, hiding severe pain for 5% of users.
- Alerting on every single CPU spike (`for: 0s`) instead of user-facing symptoms (error rate or p99 latency) sustained over a window.
- Treating a 100% SLO as realistic: 100% leaves zero error budget for deployments or maintenance.

## Real-world use
Expose `/metrics` in Prometheus format, track the Four Golden Signals on dashboards, page on sustained SLO burn or sustained high error rate/p99 latency (`for: 5m`), and send low-priority warnings to a ticket queue instead of paging.

## Model explanation
Average latency hides slow tail requests, whereas p95 and p99 show what the slowest 5% or 1% of users experience. Requiring multiple consecutive samples above a threshold (`pending` before `firing`) prevents brief spikes from paging on-call engineers and causing alert fatigue.

## Summary
Measure the Four Golden Signals with percentiles, manage reliability via SLO error budgets, and alert on sustained user-facing symptoms.
