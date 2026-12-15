# Union-Find (disjoint set union)

## Why

When edges arrive dynamically, Union-Find answers connectivity queries (`find(u) == find(v)`) and merges groups (`union(u, v)`) in near-constant amortized time instead of re-running BFS/DFS.

## How it works

Each set is a tree stored in a `parent` array where the root satisfies `parent[r] == r`.

- **Path compression**: during `find(x)`, point visited nodes directly to the root.
- **Union by rank / size**: attach the shorter (or smaller) tree under the taller (or larger) root.

```python
def find(parent, x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
```

## Common mistakes

- Setting `parent[b] = a` instead of `parent[rb] = ra`, which breaks components apart.
- Forgetting `if ra == rb: return` before adding `size[ra] += size[rb]`.
- Reading `size[x]` instead of `size[find(x)]`.

## At work

Union-Find powers Kruskal's minimum spanning tree algorithm, network connectivity monitors, image pixel region labeling, and static-analysis alias sets.

## Model explanation

Union by rank prevents tall skewed trees by always attaching the shorter tree under the root of the taller tree. Path compression further flattens the structure during find by rewiring every visited node directly to its root. Together, they keep trees almost flat and give O(alpha(n)) amortized time per operation.
