# Hands-on · compute RED percentiles and tail amplification

This is optional. Use any terminal with Python 3 installed.

## 1. Compare mean vs p95/p99 on skewed latencies

```sh
python3 -c '
import math
lat = [12] * 95 + [45] * 4 + [900]
s = sorted(lat)
p95 = s[math.ceil(0.95 * len(s)) - 1]
p99 = s[math.ceil(0.99 * len(s)) - 1]
print("mean:", round(sum(s) / len(s), 1), "p95:", p95, "p99:", p99)
'
```

Observe how `mean` stays near `22` ms while `p99` jumps to `900` ms.

## 2. Measure fan-out tail amplification and Little's Law concurrency

```sh
python3 -c '
for n in (1, 10, 50):
    prob = 1.0 - (0.99 ** n)
    print(f"fanout={n:2d} overall_tail_pct={prob * 100:.1f}%")
rate, latency_s = 400, 0.05
print("Little L =", rate * latency_s)
'
```

Verify that 50-way fan-out turns a 1% tail into ~39.5% overall tail hits.

- [ ] Run the percentile script and compare `mean` vs `p99`.
- [ ] Run the fan-out script and verify `overall_tail_pct` grows rapidly with `fanout`.
