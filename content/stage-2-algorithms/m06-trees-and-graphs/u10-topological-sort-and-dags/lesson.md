# Topological sort and DAGs

## Why

Whenever tasks have prerequisites — compiling modules, installing packages, running ETL pipelines — you need an order where every dependency runs before its dependents. That order exists if and only if the dependency graph is a **DAG** (directed acyclic graph).

## Kahn's algorithm

1. Compute the **in-degree** (number of incoming edges) for every node.
2. Enqueue all nodes with in-degree `0` (use a min-heap for deterministic lexicographical order).
3. Repeatedly pop `u`, emit `u`, and decrement `in_degree[v]` for each outgoing edge `u -> v`, enqueuing `v` when its in-degree hits `0`.
4. If `len(order) < len(nodes)`, the graph contains a cycle.

## Longest path in a DAG

Relaxing edges in topological order computes the **critical path** in O(V + E) time:

```python
for u in topo_order:
    for v in adj[u]:
        dist[v] = max(dist[v], dist[u] + 1)
```

## Common mistakes

- Pushing `v` into the queue before `indeg[v]` reaches `0`.
- Forgetting to include isolated vertices that appear in `nodes` but not in `edges`.
- Confusing edge direction `(u, v)` ("`u` before `v`") with "`u` depends on `v`".

## Model explanation

Kahn's algorithm only enqueues a vertex once its in-degree reaches zero. In any directed cycle, every vertex depends on another vertex in the cycle, so none of their in-degrees can ever drop to zero. Therefore the queue empties early and producing fewer than all vertices proves a cycle exists.
