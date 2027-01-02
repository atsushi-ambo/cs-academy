# Solutions for Network Flow and Bipartite Matching

## `edmonds_karp_max_flow`

Represent residual capacities with a list of dictionaries `cap`, one per vertex. For every valid directed edge `(u, v, c)` with `u != v` and `c > 0`, add `c` to `cap[u][v]` (summing parallel edges) and ensure the reverse entry `cap[v][u]` exists with `setdefault(u, 0)`.

In each iteration, run BFS from `source` using `collections.deque`, traversing only edges where `cap[u][v] > 0`. Stop as soon as `sink` is unreachable. Otherwise, walk `parent` backward from `sink` to `source` once to compute the `bottleneck` capacity, and a second time to subtract `bottleneck` from each forward residual edge and add `bottleneck` to each reverse residual edge. Accumulate `bottleneck` into `max_flow` and return it.

## `max_bipartite_matching`

Build a unit-capacity flow network with `source = 0`, left vertices `1..left_count`, right vertices `1 + left_count .. left_count + right_count`, and `sink = left_count + right_count + 1`. Connect `source` to every left vertex with capacity `1`, every right vertex to `sink` with capacity `1`, and each deduplicated valid pair `(u, v)` from left vertex `1 + u` to right vertex `1 + left_count + v` with capacity `1`.

Running Edmonds-Karp on this network finds augmenting paths that correspond directly to alternating paths in the bipartite graph. Because every edge has integer capacity `1`, the integrality property guarantees that the total max flow equals the maximum cardinality matching size.

## `min_cut_edges`

Build the residual graph (summing parallel edges and ignoring self-loops and zero-capacity edges) while recording unique positive-capacity directed edges `(u, v)` in `original`. Run Edmonds-Karp until no augmenting path exists from `source` to `sink`.

Finally, perform one last BFS from `source` over edges with positive remaining residual capacity (`cap[u][v] > 0`) to mark the reachable set `S`. Any original edge `(u, v)` with `reachable[u]` true and `reachable[v]` false crosses from `S` into `T` and is saturated; returning `sorted(...)` produces the deterministic list of minimum S-T cut edges.
