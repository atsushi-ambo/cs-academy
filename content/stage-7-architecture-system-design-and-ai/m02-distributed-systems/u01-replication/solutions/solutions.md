# Solutions

## `apply_log`

Copying `state` keeps the caller's dictionary untouched.
Each log entry with `seq > new_offset` updates the key and advances `new_offset`.
With `s` keys in `state` and `n` entries in `log`, time is O(s + n) and extra space is O(s).

## `monotonic_read`

Scanning `replicas` in order picks the first node that is at least as fresh as `min_offset`.
Falling back to `leader` ensures the read never moves backward in time.
With `r` replicas, time is O(r) and extra space is O(1).

## `elect_new_leader`

Filtering out unhealthy followers first prevents promoting a failed node.
Sorting key `(-follower["offset"], follower["id"])` maximizes offset and breaks ties deterministically by ID.
With `n` followers, time is O(n) and extra space is O(n) for the filtered list.

## Next practice

- Track per-user write timestamps for read-your-own-writes windows
- Simulate semi-synchronous quorum commits
- Add split-brain fencing tokens to leader promotion
