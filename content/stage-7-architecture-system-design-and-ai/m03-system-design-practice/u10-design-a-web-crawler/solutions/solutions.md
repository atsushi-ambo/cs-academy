# Solutions

## `bloom_positions`

Validate inputs and hash `f"{i}:{item}"` with `hashlib.sha256` for each hash index `i`, reducing modulo `size`. Runs in O(k) hashes.

## `bloom_add_and_check`

Compute the `k` bit positions. If all are already `1`, report `True` (probably seen); otherwise set all `k` bits to `1` and return `False`. Runs in O(k) time.

## `pick_polite_url`

Scan hosts in deterministic sorted order, skip empty queues or hosts still inside their politeness cooldown, then pop the head URL and update `last_fetch[host]`. Runs in O(H log H) for `H` hosts.

## Next practice

- Replace list `pop(0)` with `collections.deque.popleft()` for O(1) queue pops
- Add a min-heap keyed by `next_allowed_time` to pick the next ready host in O(log H)
