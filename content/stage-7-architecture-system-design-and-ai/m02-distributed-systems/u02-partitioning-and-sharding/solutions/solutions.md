# Solutions

## `range_shard`

`bisect.bisect_right` finds the insertion point after any boundary equal to `key`, matching `boundaries[i - 1] <= key < boundaries[i]`.
With `b` boundaries, binary search takes O(log b) time and O(1) extra space.

## `ring_lookup`

Checking for an empty ring avoids an `IndexError` on wrap-around.
Scanning the sorted ring returns the first node at or after `key_pos`, and falls back to `ring[0][1]` when wrapping past the end.
With `m` ring entries, linear scan takes O(m) time (or O(log m) with `bisect`) and O(1) extra space.

## `rebalance_moves`

Comparing `new_map[key] != old_shard` for every key in `old_map` counts the exact number of keys that must be transferred.
With `k` keys, time is O(k) and extra space is O(1).

## Next practice

- Optimize `ring_lookup` with `bisect_left` over a parallel positions list
- Simulate removing a node from the ring and check which neighbor absorbs its keys
- Add weighted virtual nodes so larger servers receive more keys
