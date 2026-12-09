# Hands-on · compare modulo hashing vs consistent hashing

This is optional. Run the Python snippet below in your terminal to measure how many of 1,000 keys move when expanding from 3 shards to 4 shards.

```sh
python3 - <<'EOF'
import bisect
import hashlib

def h(text):
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:4], "big")

keys = [f"user:{i}" for i in range(1000)]

# 1. Modulo hashing
mod_old = {k: h(k) % 3 for k in keys}
mod_new = {k: h(k) % 4 for k in keys}
mod_moved = sum(1 for k in keys if mod_old[k] != mod_new[k])

# 2. Consistent hashing with 50 virtual nodes per shard
def make_ring(nodes, vnodes=50):
    ring = sorted((h(f"{n}#{i}"), n) for n in nodes for i in range(vnodes))
    positions = [p for p, _ in ring]
    return ring, positions

def ring_get(ring, positions, key):
    idx = bisect.bisect_left(positions, h(key))
    return ring[0][1] if idx == len(ring) else ring[idx][1]

r3, p3 = make_ring(["s0", "s1", "s2"])
r4, p4 = make_ring(["s0", "s1", "s2", "s3"])
ch_moved = sum(1 for k in keys if ring_get(r3, p3, k) != ring_get(r4, p4, k))

print(f"Modulo moved: {mod_moved}/1000")
print(f"Consistent hashing moved: {ch_moved}/1000")
EOF
```

Expect modulo hashing to move around 750/1000 keys, while consistent hashing moves roughly 250/1000 keys (~1/4).

- [ ] Run the script and compare the two moved-key counts.
- [ ] Change `vnodes=50` to `vnodes=1` and observe how uneven the rebalance becomes.
- [ ] Print the per-shard key counts for `r4` with `vnodes=1` vs `vnodes=100`.
