# Solutions

## `count_components`

Start with `n` singleton components. Each union of two distinct roots decrements the count by 1. With path halving and union by rank, time is O(n + m * alpha(n)) and space is O(n).

## `find_redundant_edge`

Process edges in order. The first edge `(u, v)` whose endpoints already satisfy `find(u) == find(v)` closes a cycle and is returned immediately. Time is O(n + m * alpha(n)).

## `largest_component_size`

Track `size[root]` for each root and merge smaller trees under larger roots. Update `best` on every merge. Time is O(n + m * alpha(n)) and space is O(n).
