# Solutions

## `topo_sort`

Kahn's algorithm with a min-heap (`heapq`) always selects the lexicographically smallest ready vertex. Time is O((V + E) log V) and space is O(V + E).

## `has_cycle`

Run Kahn's algorithm with a FIFO queue and count processed vertices. Any cycle prevents its members from reaching in-degree 0, so `processed != len(nodes)` returns `True` in O(V + E) time.

## `longest_dag_path`

Process vertices in Kahn topological order and relax `dist[v] = max(dist[v], dist[u] + 1)`. Every predecessor of `v` is finalized before `v` is dequeued, so time is O(V + E) and space is O(V + E).
