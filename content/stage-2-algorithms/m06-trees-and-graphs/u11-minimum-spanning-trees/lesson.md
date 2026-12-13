# Minimum spanning trees (Kruskal and Prim)

## Why

A **minimum spanning tree (MST)** connects all `n` vertices of an undirected weighted graph with `n - 1` edges and the smallest possible total weight — useful for network cabling, clustering, and approximation algorithms.

## Cut property

For any partition of vertices into two non-empty sets `S` and `V - S`, the lightest edge crossing between `S` and `V - S` belongs to some MST.

- **Kruskal's algorithm** sorts all edges by weight and uses Union-Find to skip edges that would form a cycle: O(E log E).
- **Prim's algorithm** grows one tree from vertex `0` using a min-heap of frontier edges: O((V + E) log V).

## Common mistakes

- Forgetting to check `picked == n - 1` (or `len(visited) == n`) and returning a partial forest sum for a disconnected graph.
- In Prim's algorithm, forgetting `if v in visited: continue` after popping from the heap.
- Confusing an MST (minimum total tree weight) with Dijkstra's shortest-path tree (minimum distance from one source).

## Model explanation

Kruskal's algorithm sorts all edges by weight and merges separate components using Union-Find, while Prim's algorithm grows one tree from a starting vertex by repeatedly picking the lightest frontier edge from a min-heap. Both are guaranteed optimal by the cut property, because every edge they add is the minimum-weight edge crossing a cut between two vertex partitions.
