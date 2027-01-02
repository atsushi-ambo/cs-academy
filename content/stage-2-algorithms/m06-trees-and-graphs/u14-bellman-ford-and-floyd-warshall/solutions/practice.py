def bellman_ford(n, edges, start):
    """Compute single-source shortest paths in a directed graph with possible negative weights."""
    inf = float("inf")
    dist = [inf] * n
    dist[start] = 0
    for _ in range(max(0, n - 1)):
        updated = False
        for u, v, w in edges:
            if dist[u] != inf and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                updated = True
        if not updated:
            break
    for u, v, w in edges:
        if dist[u] != inf and dist[u] + w < dist[v]:
            raise ValueError("Negative cycle reachable from start")
    return dist


def has_negative_cycle(n, edges):
    """Return True if a directed graph with n vertices (0..n-1) contains any negative cycle."""
    if n <= 0:
        return False
    dist = [0] * n
    for _ in range(n - 1):
        updated = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                updated = True
        if not updated:
            return False
    for u, v, w in edges:
        if dist[u] + w < dist[v]:
            return True
    return False


def floyd_warshall(n, edges):
    """Compute all-pairs shortest paths for a directed graph with n vertices (0..n-1)."""
    inf = float("inf")
    dist = [[inf] * n for _ in range(n)]
    for i in range(n):
        dist[i][i] = 0
    for u, v, w in edges:
        if w < dist[u][v]:
            dist[u][v] = w
    for k in range(n):
        for i in range(n):
            dik = dist[i][k]
            if dik == inf:
                continue
            row_i = dist[i]
            row_k = dist[k]
            for j in range(n):
                dkj = row_k[j]
                if dkj == inf:
                    continue
                cand = dik + dkj
                if cand < row_i[j]:
                    row_i[j] = cand
    for i in range(n):
        if dist[i][i] < 0:
            raise ValueError("Negative cycle detected")
    return dist
