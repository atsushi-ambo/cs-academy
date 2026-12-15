# Hands-on · compare key distribution with 1 vs 100 virtual nodes

This is optional. Run Python 3 in your terminal to observe how virtual nodes tighten key distribution across 4 servers.

```sh
python3 -c '
import bisect, hashlib
from collections import Counter

def h(s):
    return int(hashlib.sha256(s.encode()).hexdigest(), 16) % (2**32)

for vnodes in (1, 100):
    ring = sorted((h(f"n{i}#{v}"), f"n{i}") for i in range(4) for v in range(vnodes))
    pos = [p for p, _ in ring]
    counts = Counter(ring[bisect.bisect_left(pos, h(f"key-{k}")) % len(ring)][1] for k in range(10_000))
    print(f"vnodes={vnodes}:", dict(sorted(counts.items())))
'
```

Notice how `vnodes=1` produces lopsided counts, while `vnodes=100` puts every server close to `2500` keys.

- [ ] Run the snippet and compare the spread for `vnodes=1` vs `vnodes=100`.
- [ ] Add a 5th node `n4` and count how many of the 10,000 keys change owner (it should be near 20%).
