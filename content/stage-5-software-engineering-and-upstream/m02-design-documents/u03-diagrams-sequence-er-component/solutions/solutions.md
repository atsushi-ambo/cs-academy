# Solutions

## `sequence_participants`

Maintain a `seen` set and an `order` list. For each `(src, dst, _)` message, append `src` and `dst` if not yet seen, preserving first-appearance order in O(m) time.

## `er_validation_errors`

Check each relation's left entity, right entity, and cardinality against `set(entities)` and `{"1:1", "1:N", "N:1", "M:N"}`. Collect unique error tags in a set and return them sorted.

## `has_dependency_cycle`

Run three-state DFS (`0` unvisited, `1` visiting, `2` visited) over all nodes in `deps`. Reaching a node currently in state `1` indicates a back-edge and therefore a dependency cycle in O(V + E) time.
