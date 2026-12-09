# Solutions

## `cache_aside_get`

Checking `now < expires_at` distinguishes fresh hits from expired entries.
On a miss, populating `cache[key]` only when `key in db` avoids caching missing keys, and `cache.pop(key, None)` cleans up any expired entry.
Dictionary lookups and updates take O(1) average time and O(1) extra space.

## `write_through`

Updating `db[key]` and `cache[key]` together keeps the cache immediately consistent with the database after every write.
Both dictionary assignments run in O(1) average time and O(1) extra space.

## `parse_cache_control`

Normalizing directive tokens to lowercase handles case-insensitive HTTP headers cleanly.
Rejecting `"no-store"` and `"private"` ensures shared CDN edges never serve user-private data.
With `k` characters in `header`, splitting and scanning takes O(k) time and O(k) space.

## Next practice

- Add random jitter to `now + ttl` to prevent synchronized expirations
- Implement an in-flight set to coalesce concurrent misses on the same key
- Support `s-maxage` overrides for shared CDN caches
