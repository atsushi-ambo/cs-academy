# Design a web crawler (frontier and Bloom filters)

## Why this matters

Search engines, AI training pipelines, and web archivers crawl billions of pages continuously. A production crawler must be polite to target servers, resilient to spider traps, and memory-efficient when tracking seen URLs.

## Crawler pipeline

```text
Seed URLs --> URL Frontier (Priority + Per-Host Politeness Queues)
                  |
                  v
             HTML Downloader (respect robots.txt)
                  |
                  v
             Content Dedup (SHA-256 / SimHash) --> Link Extractor --> URL Normalizer --> Bloom Filter --> Frontier
```

## Key design decisions

- **Per-host queues (politeness)**: Route all URLs for `example.com` to one queue with a timestamp gate so the site is never hammered.
- **Bloom filters**: Track billions of visited URLs in gigabytes instead of terabytes; zero false negatives and tunable false positive rate.
- **URL normalization**: Lowercase scheme/host, strip `#fragments`, and clean trailing slashes before deduplication.
- **Spider trap defenses**: Enforce max path depth, URL length limits, and per-host page budgets.

## Common mistakes

- Using a single global FIFO queue, which fires bursts of concurrent requests at one domain.
- Lowercasing the URL path (paths like `/Wiki/Python` can be case-sensitive on Linux servers).
- Skipping content deduplication, wasting compute on mirrored or syndicated pages.

## Summary

Combine a polite per-host URL frontier, URL normalization, Bloom filter deduplication, and content hashing to crawl the web safely at scale.

### Model answer

A URL frontier separates URLs into per-host back queues and tracks each host's last fetch time so workers respect robots.txt crawl delays and never overwhelm a single site. To avoid recrawling billions of URLs without exhausting RAM, crawlers use a Bloom filter bit array with multiple hash functions. A Bloom filter never produces false negatives, and a tiny false positive rate simply means skipping an occasional unseen URL, which is an acceptable trade-off for massive memory savings.
