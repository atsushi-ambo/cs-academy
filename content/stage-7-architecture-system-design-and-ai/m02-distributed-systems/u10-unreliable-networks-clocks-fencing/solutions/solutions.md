# Solutions

## `is_lease_valid`

Checking `now_mono + safety_margin < lease_expiry_mono` ensures the lease still has strictly more than `safety_margin` left on a monotonic clock.
Runs in O(1) time and O(1) space.

## `apply_fenced_write`

Copying `state["data"]` keeps inputs immutable, and rejecting `token <= max_token` prevents delayed zombie-leader writes or replays from corrupting newer state.
Copying `d` keys takes O(d) time and space; the token check itself is O(1).

## `hlc_receive`

Setting `new_l = max(local_pt, local_l, remote_l)` keeps the clock aligned with physical time while never moving backward, and incrementing `new_c` on ties guarantees `(new_l, new_c)` is strictly greater than both the local and remote timestamps.
Runs in O(1) time and O(1) space.

## Next practice

- Implement the local-event HLC tick rule (`hlc_send(local_pt, local_l, local_c)`)
- Add per-key fencing tokens instead of a single global `max_token`
- Simulate exponential backoff with jitter for retrying timed-out RPCs
