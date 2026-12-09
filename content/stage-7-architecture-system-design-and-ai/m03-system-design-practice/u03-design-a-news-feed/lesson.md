# Design a news feed

## Why this matters

News feeds (X/Twitter, Instagram, LinkedIn) sit at the intersection of high read QPS, skewed follower graphs, and constantly changing timelines.

## Hybrid fan-out architecture

```text
Regular author post  -->  fan-out workers  -->  push to followers' feed caches
Celebrity post       -->  author post DB   -->  pulled & merged on reader's request
                                                      |
                                                      v
                                    dedupe + sort/rank + cursor page
```

## Key design decisions

- **Hybrid fan-out**: Push posts from normal accounts into Redis feed caches for fast reads, while pulling celebrity accounts at read time to avoid million-write spikes.
- **Chronological merging & deduplication**: Combine pre-computed push feeds with pulled celebrity timelines, remove duplicate IDs, and use a deterministic tie-breaker (`(-ts, id)`).
- **Cursor pagination**: Pass the last item's `ts` (or ID) as `cursor_ts` and query `ts < cursor_ts` so newly arriving posts never duplicate or skip items mid-scroll.

## Common mistakes

- Using `OFFSET` pagination on a live feed, causing users to see repeated posts whenever new items are inserted.
- Using `<=` instead of `<` with a cursor, repeating the boundary item on the next page.
- Pushing celebrity posts synchronously in the HTTP request path.

## Summary

Use hybrid fan-out to balance read latency and write amplification, deduplicate merged timelines, and paginate with strict cursors.

### Model answer

Pure fan-out-on-write makes reads fast but causes massive write amplification when a celebrity with millions of followers posts. Pure fan-out-on-read avoids write spikes but forces expensive merges on every feed load. Hybrid fan-out pushes posts from regular users into follower caches and pulls celebrity posts at read time. For scrolling, cursor pagination filters strictly by the last seen timestamp or ID so newly inserted posts never shift offsets and cause duplicates.
