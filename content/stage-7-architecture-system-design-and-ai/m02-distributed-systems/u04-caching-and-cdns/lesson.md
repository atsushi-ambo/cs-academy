# Caching and CDNs

## Why this matters

Caching is often the single highest-leverage way to reduce latency and database load.
CDNs extend caching to edge servers around the globe so static assets and public API responses stay milliseconds away from users.

## Cache-aside + CDN flow

```text
browser -> CDN edge (Cache-Control) -> app server -> Redis cache (TTL) -> database
               |                                          |
          edge hit (fast)                            cache hit (fast)
```

Requests stop at the closest layer that holds a fresh, permitted copy of the data.

## Example

```python
cache = {}
db = {"page:home": "<h1>Hi</h1>"}
now, ttl = 100, 60

if "page:home" in cache and now < cache["page:home"][1]:
    value = cache["page:home"][0]
else:
    value = db["page:home"]
    cache["page:home"] = (value, now + ttl)
print(value, cache["page:home"][1])
```

This prints `<h1>Hi</h1> 160`.

## Common mistakes

- Treating `now == expires_at` as a hit instead of expired (`now < expires_at`).
- Caching `Cache-Control: private` responses on a shared CDN, leaking one user's data to another.
- Letting hundreds of concurrent requests rebuild the same expired hot key simultaneously (cache stampede).

## At work

- Add small random jitter to TTLs so many keys created together do not expire at the exact same second.
- Use single-flight locks or background refresh for hot keys to prevent thundering herds.
- Track hit ratio alongside p95 latency—a low hit ratio means the cache adds overhead without saving DB load.

## Summary

Cache-aside and write-through trade read-miss latency against write cost; TTLs bound staleness; single-flight stops stampedes; and CDNs rely on `Cache-Control` headers to safely serve public content from nearby edge servers.

### Model answer

In cache-aside, the application loads data into the cache only after a cache miss, whereas write-through updates both the database and cache on every write. A cache stampede occurs when a popular key expires and many concurrent requests miss at the same time, overwhelming the database. A CDN must never cache responses marked private because they contain user-specific data that would leak to other users from a shared edge server.
