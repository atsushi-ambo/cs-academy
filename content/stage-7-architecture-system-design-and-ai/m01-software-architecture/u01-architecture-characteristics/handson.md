# Hands-on · compute SLA budgets and p99 latency

This is optional. Use any terminal with Python 3 installed.

## 1. Compare monthly error budgets across nines

```sh
python3 -c '
month = 30 * 24 * 60
for sla in (99.0, 99.9, 99.95, 99.99):
    budget = month * (1 - sla / 100)
    print(f"SLA {sla:>5}% -> {budget:>6.2f} min/month")
'
```

Expect `99.0%` to allow `432.00` minutes and `99.99%` to allow only `4.32` minutes.

## 2. Inspect p50, p95, and p99 on synthetic latency samples

```sh
python3 -c '
import math
samples = sorted([12, 14, 11, 15, 13, 12, 16, 14, 13, 12, 15, 11, 14, 13, 12, 17, 13, 14, 85, 410])
for pct in (50, 95, 99):
    val = samples[math.ceil((pct / 100) * len(samples)) - 1]
    print(f"p{pct}: {val} ms")
'
```

Compare `p50` (`13 ms`), `p95` (`85 ms`), and `p99` (`410 ms`).

- [ ] Run the SLA budget table and note the 10x jump per nine.
- [ ] Run the percentile script and compare p50 with p99.
