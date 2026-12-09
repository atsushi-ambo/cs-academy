# Solutions

## `fanout_post`

Check `len(followers) >= celebrity_threshold` first to prevent write amplification for high-fanout authors.
For regular authors, prepend `post_id` to each follower's feed list in O(f) fan-out steps (using `setdefault` to initialize missing entries).

## `merge_feeds`

Collect unique posts across all timelines using a `seen` set, then sort by `(-post["ts"], post["id"])` for newest-first order with deterministic tie-breaking.
With `n` total posts across all feeds, deduplication takes O(n) time and sorting takes O(n log n) time.

## `paginate_feed`

Reject negative `limit`, filter strictly by `post["ts"] < cursor_ts` when a cursor is supplied, and return the page alongside `page[-1]["ts"]` (or `None` if empty).
Filtering takes O(n) time and O(n) space in Python.

## Next practice

- Replace `insert(0, ...)` with a `collections.deque(maxlen=200)` to bound feed cache memory
- Add a ranking function combining freshness decay with likes and comments
- Implement k-way merge with `heapq.merge` for pre-sorted feeds
