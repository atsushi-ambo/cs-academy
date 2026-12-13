# Solutions

## `ring_position`

Hash `label` with `hashlib.sha256` so the position is deterministic across processes, convert the hex digest to an integer, and reduce modulo `ring_size`. Runs in O(len(label)) time.

## `build_ring`

Generate `vnodes` virtual labels (`f"{node}#{i}"`) per physical node, map each to its ring position, and sort the tuples. For `N` nodes and `V` vnodes, sorting takes O(NV log(NV)).

## `locate_node`

Extract sorted positions, hash `key`, and run `bisect.bisect_left` modulo `len(ring)` for clockwise wrap-around. Lookup is O(log M) after building the position list.

## Next practice

- Cache the `positions` list inside a `HashRing` class so lookups stay O(log M) without rebuilding the list
- Extend `locate_node` to return `R` distinct physical nodes for replication
