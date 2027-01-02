def edmonds_karp_max_flow(n, edges, source, sink):
    """Return the integer maximum flow from source to sink using Edmonds-Karp."""
    from collections import deque

    if n <= 0 or source == sink or not (0 <= source < n and 0 <= sink < n):
        return 0

    cap = [{} for _ in range(n)]
    for u, v, c in edges:
        if u == v or c <= 0 or not (0 <= u < n and 0 <= v < n):
            continue
        cap[u][v] = cap[u].get(v, 0) + c
        cap[v].setdefault(u, 0)

    max_flow = 0
    while True:
        parent = [-1] * n
        parent[source] = source
        queue = deque([source])
        while queue and parent[sink] == -1:
            u = queue.popleft()
            for v, rem in cap[u].items():
                if rem > 0 and parent[v] == -1:
                    parent[v] = u
                    queue.append(v)
        if parent[sink] == -1:
            break

        bottleneck = None
        v = sink
        while v != source:
            u = parent[v]
            rem = cap[u][v]
            bottleneck = rem if bottleneck is None else min(bottleneck, rem)
            v = u

        v = sink
        while v != source:
            u = parent[v]
            cap[u][v] -= bottleneck
            cap[v][u] += bottleneck
            v = u

        max_flow += bottleneck

    return max_flow


def max_bipartite_matching(left_count, right_count, pairs):
    """Return the maximum cardinality bipartite matching size via max-flow reduction."""
    from collections import deque

    if left_count <= 0 or right_count <= 0:
        return 0

    source = 0
    right_offset = 1 + left_count
    sink = right_offset + right_count
    total = sink + 1
    cap = [{} for _ in range(total)]

    def add_edge(u, v, c):
        cap[u][v] = cap[u].get(v, 0) + c
        cap[v].setdefault(u, 0)

    for u in range(left_count):
        add_edge(source, 1 + u, 1)
    for v in range(right_count):
        add_edge(right_offset + v, sink, 1)

    seen = set()
    for u, v in pairs:
        if 0 <= u < left_count and 0 <= v < right_count and (u, v) not in seen:
            seen.add((u, v))
            add_edge(1 + u, right_offset + v, 1)

    matching = 0
    while True:
        parent = [-1] * total
        parent[source] = source
        queue = deque([source])
        while queue and parent[sink] == -1:
            u = queue.popleft()
            for v, rem in cap[u].items():
                if rem > 0 and parent[v] == -1:
                    parent[v] = u
                    queue.append(v)
        if parent[sink] == -1:
            break

        bottleneck = None
        v = sink
        while v != source:
            u = parent[v]
            rem = cap[u][v]
            bottleneck = rem if bottleneck is None else min(bottleneck, rem)
            v = u

        v = sink
        while v != source:
            u = parent[v]
            cap[u][v] -= bottleneck
            cap[v][u] += bottleneck
            v = u

        matching += bottleneck

    return matching


def min_cut_edges(n, edges, source, sink):
    """Return sorted unique original directed (u, v) edges crossing the min S-T cut."""
    from collections import deque

    if n <= 0 or source == sink or not (0 <= source < n and 0 <= sink < n):
        return []

    cap = [{} for _ in range(n)]
    original = set()
    for u, v, c in edges:
        if u == v or c <= 0 or not (0 <= u < n and 0 <= v < n):
            continue
        cap[u][v] = cap[u].get(v, 0) + c
        cap[v].setdefault(u, 0)
        original.add((u, v))

    while True:
        parent = [-1] * n
        parent[source] = source
        queue = deque([source])
        while queue and parent[sink] == -1:
            u = queue.popleft()
            for v, rem in cap[u].items():
                if rem > 0 and parent[v] == -1:
                    parent[v] = u
                    queue.append(v)
        if parent[sink] == -1:
            break

        bottleneck = None
        v = sink
        while v != source:
            u = parent[v]
            rem = cap[u][v]
            bottleneck = rem if bottleneck is None else min(bottleneck, rem)
            v = u

        v = sink
        while v != source:
            u = parent[v]
            cap[u][v] -= bottleneck
            cap[v][u] += bottleneck
            v = u

    reachable = [False] * n
    reachable[source] = True
    queue = deque([source])
    while queue:
        u = queue.popleft()
        for v, rem in cap[u].items():
            if rem > 0 and not reachable[v]:
                reachable[v] = True
                queue.append(v)

    return sorted((u, v) for u, v in original if reachable[u] and not reachable[v])
