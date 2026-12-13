# Hands-on · measure a Bloom filter false positive rate

This is optional. Run Python 3 in your terminal to insert 200 URLs into a 2048-bit Bloom filter and test 200 unseen URLs.

```sh
python3 -c '
import hashlib
m, k = 2048, 5
bits = [0] * m
def pos(s):
    return [int(hashlib.sha256(f"{i}:{s}".encode()).hexdigest(), 16) % m for i in range(k)]

for n in range(200):
    for p in pos(f"https://example.com/page/{n}"):
        bits[p] = 1

fp = sum(1 for n in range(200, 400) if all(bits[p] for p in pos(f"https://example.com/page/{n}")))
print(f"false_positives={fp}/200 ({fp/2:.1f}%)")
'
```

Expect a low false positive rate (roughly 1–3%).

- [ ] Run the snippet and note the false positive percentage.
- [ ] Shrink `m` from `2048` to `512` and observe how the false positive rate climbs sharply.
