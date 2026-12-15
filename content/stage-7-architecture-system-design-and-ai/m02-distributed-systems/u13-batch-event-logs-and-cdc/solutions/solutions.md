# Solutions

## `map_reduce_word_count`

Splitting and lowercasing words in the map step, grouping by key in the shuffle step, and summing in the reduce step implements a complete in-memory MapReduce pipeline.
For `w` total words, time is O(w) and space is O(w).

## `append_partitioned_log`

Hashing `key` with `sum(ord(c) for c in key) % len(new_partitions)` guarantees every event for the same key lands in the same partition with a monotonically increasing offset.
Copying the partitions takes O(P + M) time for `P` partitions and `M` total existing entries.

## `apply_cdc_events`

Replaying `"c"` and `"u"` as assignments and `"d"` as `pop(key, None)` on a copied dict keeps the derived store synchronized and idempotent on repeated deletes.
For `s` existing keys and `e` events, time is O(s + e) and space is O(s + e).

## Next practice

- Add a combiner step to `map_reduce_word_count` to pre-aggregate per chunk before shuffling
- Implement log compaction that retains only the latest offset per key in a partition
- Track a per-partition consumer checkpoint dict alongside `apply_cdc_events`
