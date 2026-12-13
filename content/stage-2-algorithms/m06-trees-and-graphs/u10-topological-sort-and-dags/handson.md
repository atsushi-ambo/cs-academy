# Hands-on

Save this script as `topo_demo.py` in a scratch directory and run `python3 topo_demo.py`.

```python
import heapq

nodes = ["lint", "compile", "test", "package"]
edges = [("lint", "compile"), ("compile", "test"), ("test", "package")]

adj = {n: [] for n in nodes}
indeg = {n: 0 for n in nodes}
for u, v in edges:
    adj[u].append(v)
    indeg[v] += 1

heap = [n for n in nodes if indeg[n] == 0]
heapq.heapify(heap)
order = []
while heap:
    u = heapq.heappop(heap)
    order.append(u)
    for v in adj[u]:
        indeg[v] -= 1
        if indeg[v] == 0:
            heapq.heappush(heap, v)

print(order)
```

Expected output

```text
['lint', 'compile', 'test', 'package']
```

Add a cycle edge `("package", "compile")` and check that `len(order) < len(nodes)`.
