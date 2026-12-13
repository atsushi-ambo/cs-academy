# Solutions

## `dedupe_event`

Validate `event_id`, return `False` if already in `seen_ids`, otherwise add it and return `True`. Runs in O(1) average time.

## `backoff_delay`

Validate non-negative integer `attempt` and positive bounds, then compute `min(cap_sec, base_sec * (2 ** attempt))`. Runs in O(1) time.

## `route_notification`

Short-circuit duplicate event IDs, record the new ID, intersect requested channels with the user's opted-in channels, and return dispatch tuples in requested order. Runs in O(C) for `C` requested channels.

## Next practice

- Add full-jitter backoff (`random.uniform(0, delay)`)
- Add per-user daily SMS frequency caps before routing
