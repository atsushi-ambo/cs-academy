# Solutions

## `lookup_lsm`

Checking `memtable` first and then iterating `sstables` from newest to oldest guarantees the latest write wins.
Returning `table[key]` immediately even when it is `None` ensures tombstones shadow older values.
With `L` SSTables, lookup takes O(L) dictionary checks and O(1) extra space.

## `compact_sstables`

Applying `older` entries first and then `newer` entries overwrites stale values with newer ones (including tombstones).
When `drop_tombstones` is `True`, filtering out `v is None` reclaims space at the bottommost level.
With `n` total entries and `m` unique keys, time is O(n + m log m) and space is O(m).

## `btree_search_leaf`

`bisect.bisect_right(keys, target)` finds the insertion point after any existing equal separator key, which matches the B-tree invariant `keys[i - 1] <= target < keys[i]`.
Binary search runs in O(log k) time and O(1) extra space.

## Next practice

- Implement a two-pointer O(n) merge for `compact_sstables` without sorting
- Add per-SSTable Bloom filters to skip disk lookups for missing keys
- Model B-tree leaf splits when a page exceeds its key capacity
