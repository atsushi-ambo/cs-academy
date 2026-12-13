def kruskal_mst_weight(n, edges):
    if n <= 1:
        return 0
    parent = list(range(n))
    rank = [0] * n

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    total = 0
    picked = 0
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        ru, rv = find(u), find(v)
        if ru == rv:
            continue
        if rank[ru] < rank[rv]:
            ru, rv = rv, ru
        parent[rv] = ru
        if rank[ru] == rank[rv]:
            rank[ru] += 1
        total += w
        picked += 1
        if picked == n - 1:
            return total
    return None


def prim_mst_weight(n, edges):
    import heapq

    if n <= 1:
        return 0
    adj = {i: [] for i in range(n)}
    for u, v, w in edges:
        adj[u].append((w, v))
        adj[v].append((w, u))

    visited = {0}
    heap = list(adj[0])
    heapq.heapify(heap)
    total = 0
    while heap and len(visited) < n:
        w, v = heapq.heappop(heap)
        if v in visited:
            continue
        visited.add(v)
        total += w
        for nw, nxt in adj[v]:
            if nxt not in visited:
                heapq.heappush(heap, (nw, nxt))
    return total if len(visited) == n else None


def mst_edges(n, edges):
    if n <= 1:
        return []
    parent = list(range(n))
    rank = [0] * n

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    chosen = []
    for u, v, w in sorted(edges, key=lambda e: (e[2], e[0], e[1])):
        ru, rv = find(u), find(v)
        if ru == rv:
            continue
        if rank[ru] < rank[rv]:
            ru, rv = rv, ru
        parent[rv] = ru
        if rank[ru] == rank[rv]:
            rank[ru] += 1
        chosen.append((u, v, w))
        if len(chosen) == n - 1:
            return chosen
    return None
