# Hands-on

Save this script as `mst_demo.py` in a scratch directory and run `python3 mst_demo.py`.

```python
import heapq

n = 4
edges = [(0, 1, 1), (0, 2, 4), (1, 2, 2), (1, 3, 5), (2, 3, 3)]

# Kruskal
parent = list(range(n))
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x

kruskal_total = 0
for u, v, w in sorted(edges, key=lambda e: e[2]):
    ru, rv = find(u), find(v)
    if ru != rv:
        parent[rv] = ru
        kruskal_total += w

# Prim
adj = {i: [] for i in range(n)}
for u, v, w in edges:
    adj[u].append((w, v))
    adj[v].append((w, u))
visited = {0}
heap = list(adj[0])
heapq.heapify(heap)
prim_total = 0
while heap and len(visited) < n:
    w, v = heapq.heappop(heap)
    if v in visited:
        continue
    visited.add(v)
    prim_total += w
    for nw, nxt in adj[v]:
        if nxt not in visited:
            heapq.heappush(heap, (nw, nxt))

print(kruskal_total, prim_total)
```

Expected output

```text
6 6
```

Change edge `(0, 3, 1)` into `edges` and confirm both algorithms drop to `4`.
