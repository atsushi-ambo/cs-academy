# Hands-on · simulate TTL caching and CDN Cache-Control headers

This is optional. Run the Python snippet below in your terminal to test cache-aside TTL behavior and inspect `Cache-Control` headers.

```sh
python3 - <<'EOF'
cache = {}
db = {"hero": "v1"}
hits = misses = 0

def get(key, now, ttl=30):
    global hits, misses
    if key in cache and now < cache[key][1]:
        hits += 1
        return cache[key][0]
    misses += 1
    val = db[key]
    cache[key] = (val, now + ttl)
    return val

for t in (0, 10, 20, 30, 40):
    val = get("hero", now=t, ttl=30)
    print(f"t={t:2d} -> {val} (hits={hits}, misses={misses})")

print("hit ratio:", hits / (hits + misses))
EOF
```

Expect misses at `t=0` and `t=30` (when the 30s TTL expires) and hits at `t=10`, `t=20`, and `t=40`, giving a hit ratio of `0.6`.

- [ ] Run the script and verify the hit ratio is `0.6`.
- [ ] Update `db["hero"] = "v2"` at `t=15` and observe that `t=20` still serves `"v1"` until the TTL expires at `t=30`.
- [ ] If you have `curl`, inspect a public site's header with `curl -sI https://example.com | grep -i cache-control`.
