# Solutions

## `encode_base62`

Use `type(num) is not int` so `bool` (a subclass of `int` in Python) is rejected alongside floats and strings.
Repeatedly divide by 62 with `divmod` and reverse the collected digits.
For a number `num`, this runs in O(log62(num)) time and space.

## `decode_base62`

Map each Base62 character to its value `0..61` and accumulate `total = total * 62 + value`.
For a code of length `k`, this runs in O(k) time and O(1) extra space (the 62-character table is constant size).

## `resolve_short_code`

Check `cache` first for O(1) average hit latency. On a miss, query `db` and backfill `cache[code]` before returning.
When neither contains `code`, return `None` without polluting `cache`.

## Next practice

- Add a collision-retry helper for SHA-256 hash-and-truncate
- Add TTL expiration timestamps to cached entries
- Estimate Redis memory needed to cache the top 20% of URLs
