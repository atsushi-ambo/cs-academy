# Solutions

## `acquire_lock`

Copying `lock_table` and separating `others` from `tx_id` makes the 2PL compatibility rules explicit: `"S"` succeeds when no other holder holds `"X"`, and `"X"` succeeds only when `others` is empty (supporting upgrades when `tx_id` is the sole `"S"` holder).
Time is O(K + H) for copying the lock table with `K` keys and `H` total holders.

## `has_deadlock`

Three-color DFS tracks `visiting` (nodes on the current path) and `visited` (nodes proved acyclic).
Reaching a node in `visiting` proves a directed cycle exists. Time is O(V + E) and space is O(V).

## `ssi_should_abort`

After filtering out self-edges (`u == v`), a two-edge chain `t1 -> t2 -> t3` exists if and only if some edge's destination `t2` also appears as the source of another valid edge.
Building `outgoing` and checking destinations takes O(E) time and O(V) space.

## Next practice

- Add predicate/range locks (index-range locks) to `acquire_lock` to prevent phantoms under 2PL
- Implement victim selection (aborting the youngest transaction) when `has_deadlock` finds a cycle
- Track commit timestamps alongside rw-antidependency edges to reduce SSI false positives
