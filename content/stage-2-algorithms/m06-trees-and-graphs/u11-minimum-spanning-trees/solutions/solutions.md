# Solutions

## `kruskal_mst_weight`

Sort edges by weight and merge distinct components with Union-Find until `n - 1` edges are chosen. Time is O(E log E) and space is O(V + E).

## `prim_mst_weight`

Build an adjacency list and grow the tree from vertex `0` with a min-heap of `(weight, vertex)`. Skip already-visited vertices on pop. Time is O((V + E) log V).

## `mst_edges`

Run Kruskal's algorithm with deterministic tie-breaking `(w, u, v)` and collect each accepted edge tuple. Return `None` if fewer than `n - 1` edges are selected.
