# Compute percentiles and alert states locally

These optional commands run in your own terminal using Python. They are not graded.

## 1. Compare mean vs p95 latency on skewed data

```sh
python3 -c '
import math, statistics
ms = [10, 11, 12, 12, 13, 14, 15, 15, 16, 18, 20, 21, 22, 24, 25, 28, 30, 35, 40, 1200]
s = sorted(ms)
p95 = s[math.ceil(0.95 * len(s)) - 1]
print("mean:", round(statistics.mean(ms), 1), "ms | p95:", p95, "ms")
'
```

## 2. Check an SLO error budget

```sh
python3 -c '
total = 100_000
bad = 60
slo = 0.999
allowed = total * (1 - slo)
print("allowed bad:", allowed, "| remaining:", allowed - bad)
'
```

## Check your notes
- Notice how a single 1200 ms request shifts the mean only slightly while showing up clearly at p95/p99.
- Record why an alert transitions `ok -> pending -> firing`.
