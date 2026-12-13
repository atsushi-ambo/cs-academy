# Hands-on · downsample raw metrics into 60-second buckets

This is optional. Run Python 3 in your terminal to roll up 10-second CPU samples into 1-minute averages.

```sh
python3 -c '
from collections import defaultdict
samples = [(0, 40), (10, 50), (20, 60), (60, 80), (70, 90), (80, 100)]
buckets = defaultdict(list)
for ts, val in samples:
    buckets[(ts // 60) * 60].append(val)
for b in sorted(buckets):
    print(f"bucket={b} avg={sum(buckets[b])/len(buckets[b]):.1f}")
'
```

Expect `bucket=0 avg=50.0` and `bucket=60 avg=90.0`.

- [ ] Run the snippet and verify the 2 rolled-up buckets.
- [ ] Add a `(120, 95)` sample and confirm a third bucket `bucket=120` appears.
