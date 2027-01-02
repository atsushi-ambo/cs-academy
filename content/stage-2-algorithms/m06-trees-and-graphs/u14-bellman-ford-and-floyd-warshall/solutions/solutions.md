# Solutions for Negative-Weight Shortest Paths: Bellman-Ford and Floyd-Warshall

## `bellman_ford`

Initialize `dist = [float("inf")] * n` with `dist[start] = 0`. Relax every directed edge `(u, v, w)` up to `n - 1` times whenever `dist[u] != float("inf")`, breaking early if an entire pass makes no update. Run one final pass over `edges`: if any reachable edge can still decrease `dist[v]`, raise `ValueError` because a negative cycle is reachable from `start`.

## `has_negative_cycle`

Use the virtual super-source trick by initializing `dist = [0] * n`. Because every vertex starts at finite distance `0`, disconnected components and negative self-loops are both checked. Relax up to `n - 1` passes (returning `False` early if no distance changes); then return `True` if any edge can still relax on the `n`-th check.

## `floyd_warshall`

Create an `n x n` matrix filled with `float("inf")`, set diagonal entries to `0`, and load each edge with `if w < dist[u][v]: dist[u][v] = w` to handle parallel edges and negative self-loops safely. Run the triple loop with intermediate vertex `k` outermost, skipping `inf` legs. After completion, check whether any diagonal `dist[i][i] < 0`; if so, raise `ValueError`.
