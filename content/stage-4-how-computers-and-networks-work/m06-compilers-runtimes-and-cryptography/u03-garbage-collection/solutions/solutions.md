# Solutions

## `refcount_reclaim`

Compute incoming reference counts from `roots` and all `heap` edges. Repeatedly pop zero-refcount objects, add them to `freed`, and decrement their children's counts. Time is O(V + E).

## `mark_and_sweep`

Run iterative DFS from all valid `roots` to build `live`, then compute `garbage = set(heap) - live`. Handles arbitrary cycles in O(V + E) time.

## `find_leaked_cycles`

Compare true unreachable `garbage` (from mark-and-sweep) against `freed` (from pure reference counting). Their set difference `garbage - freed` is exactly the set of objects leaked by unreachable cycles.
