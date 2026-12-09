# Design a URL shortener

## Why this matters

A URL shortener (like TinyURL or Bitly) is the classic read-heavy system design problem. It teaches keyspace math, ID generation trade-offs, HTTP redirect semantics, and cache-aside reads.

## Request flow

```text
Write: POST /shorten  -->  validate URL  -->  generate Base62 code  -->  save to DB
Read:  GET /{code}    -->  check Redis cache  --miss-->  query DB  -->  fill cache  -->  301/302 redirect
```

## Key design decisions

- **Base62 keyspace**: 62 URL-safe characters (`0-9`, `a-z`, `A-Z`) give `62**7` (~3.5 trillion) 7-character codes.
- **Counter ID vs hash-and-truncate**: A unique counter encoded in Base62 never collides; hash-and-truncate avoids predictable sequences but needs a database uniqueness check and retry on collision.
- **HTTP 301 vs 302**: Use `301` to offload repeat traffic to browser caches, or `302` when every click must hit your server for analytics.
- **Cache-aside**: Hot links are served from memory in sub-millisecond time while cold misses fall back to the database.

## Common mistakes

- Forgetting to validate the URL scheme (`http://` / `https://`), opening an open-redirect or `javascript:` XSS vector.
- Returning `301` when the requirements explicitly ask for real-time click counting.
- Caching negative misses without care or mutating the database during reads.

## Summary

Validate input URLs, size your Base62 keyspace, pick 301 or 302 intentionally, and place a cache-aside layer in front of the database for read-heavy redirects.

### Model answer

Counter-based Base62 encoding guarantees unique short codes without collisions, though sequential IDs can be guessed. Hash-and-truncate produces non-sequential codes, but truncated hashes can collide and must be checked against the database with a salt retry. For redirects, HTTP 301 lets browsers cache the target URL and reduces server load, while HTTP 302 sends every click back to the server so you can track analytics accurately.
