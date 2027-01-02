# Solutions for Classical AI Search: A* Pathfinding and Minimax Alpha-Beta

## `astar_grid`

Import `heapq` inside the function so it stays self-contained. First validate grid bounds and confirm neither `start` nor `goal` is a wall (`1`); return `[start]` immediately when `start == goal`. Maintain a min-heap of `(f, g, cell)` tuples where `f = g + manhattan(cell)`, a `best_g` dict to skip stale heap entries, and a `parent` map to reconstruct the path once `goal` is popped. Reversing the backward chain from `goal` to `start` yields a guaranteed shortest 4-neighbor path, or `[]` if the queue empties.

## `minimax_value`

Treat numeric leaves (`int` or `float`, excluding `bool`) as the recursion base case and return their value directly. For any non-empty list of child subtrees, evaluate every child with `not maximizing` so players alternate turns, then return `max(values)` for MAX or `min(values)` for MIN.

## `alphabeta_count`

Keep a `leaves` counter in the outer scope and run a nested recursive `search(node, is_max, alpha, beta)` with `nonlocal leaves`. Increment `leaves` only at numeric leaf nodes. Update `alpha` on MAX nodes and `beta` on MIN nodes, and break out of the remaining siblings as soon as `alpha >= beta`. Return `(root_value, leaves)` so callers can confirm the root value matches Minimax while inspecting fewer leaves on well-ordered trees.
