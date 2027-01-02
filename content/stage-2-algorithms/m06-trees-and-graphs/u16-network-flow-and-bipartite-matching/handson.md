# Terminal Lab: Edmonds-Karp, Min-Cut, and Bipartite Matching

Run these self-contained `python3` experiments in your terminal to watch Edmonds-Karp choose shortest augmenting paths via BFS, extract the saturated min-cut edges, and verify the bipartite matching reduction.

## Step 1: Trace BFS augmenting paths on the 6-node network

```sh
python3 - <<'EOF'
from collections import deque

def trace_edmonds_karp(n, edges, source, sink):
    cap = [{} for _ in range(n)]
    original = set()
    for u, v, c in edges:
        if u == v or c <= 0:
            continue
        cap[u][v] = cap[u].get(v, 0) + c
        cap[v].setdefault(u, 0)
        original.add((u, v))

    max_flow = 0
    step = 0
    while True:
        parent = [-1] * n
        parent[source] = source
        q = deque([source])
        while q and parent[sink] == -1:
            u = q.popleft()
            for v, rem in cap[u].items():
                if rem > 0 and parent[v] == -1:
                    parent[v] = u
                    q.append(v)
        if parent[sink] == -1:
            break
        path = []
        v = sink
        bottleneck = None
        while v != source:
            u = parent[v]
            path.append(v)
            bottleneck = cap[u][v] if bottleneck is None else min(bottleneck, cap[u][v])
            v = u
        path.append(source)
        path.reverse()
        v = sink
        while v != source:
            u = parent[v]
            cap[u][v] -= bottleneck
            cap[v][u] += bottleneck
            v = u
        max_flow += bottleneck
        step += 1
        print(f"step {step}: path={path} bottleneck={bottleneck} total={max_flow}")

    reachable = [False] * n
    reachable[source] = True
    q = deque([source])
    while q:
        u = q.popleft()
        for v, rem in cap[u].items():
            if rem > 0 and not reachable[v]:
                reachable[v] = True
                q.append(v)
    cut = sorted((u, v) for u, v in original if reachable[u] and not reachable[v])
    return max_flow, cut

edges = [
    (0, 1, 16), (0, 2, 13),
    (1, 2, 10), (1, 3, 12),
    (2, 1, 4), (2, 4, 14),
    (3, 2, 9), (3, 5, 20),
    (4, 3, 7), (4, 5, 4),
]
flow, cut = trace_edmonds_karp(6, edges, 0, 5)
print("max_flow:", flow)
print("min_cut:", cut)
print("cut_capacity:", sum(c for u, v, c in edges if (u, v) in cut))
EOF
```

Expected output summary: `max_flow: 23`, `min_cut: [(1, 3), (4, 3), (4, 5)]`, `cut_capacity: 23`.

## Step 2: Run a bipartite matching reduction

```sh
python3 - <<'EOF'
from collections import deque

def max_matching(left_n, right_n, pairs):
    s = 0
    ro = 1 + left_n
    t = ro + right_n
    cap = [{} for _ in range(t + 1)]
    def add(u, v, c):
        cap[u][v] = cap[u].get(v, 0) + c
        cap[v].setdefault(u, 0)
    for u in range(left_n):
        add(s, 1 + u, 1)
    for v in range(right_n):
        add(ro + v, t, 1)
    for u, v in sorted(set(pairs)):
        add(1 + u, ro + v, 1)
    total = 0
    while True:
        parent = [-1] * (t + 1)
        parent[s] = s
        q = deque([s])
        while q and parent[t] == -1:
            u = q.popleft()
            for v, rem in cap[u].items():
                if rem > 0 and parent[v] == -1:
                    parent[v] = u
                    q.append(v)
        if parent[t] == -1:
            return total
        v = t
        while v != s:
            u = parent[v]
            cap[u][v] -= 1
            cap[v][u] += 1
            v = u
        total += 1

pairs = [(0, 0), (0, 1), (1, 0), (2, 1), (2, 2), (0, 0)]
print("matching size:", max_matching(3, 3, pairs))
EOF
```

## Step 3: 壊して観察する（Break and observe）

1. In Step 1, comment out `cap[v][u] += bottleneck` and run on `[(0, 1, 1), (1, 2, 1), (2, 5, 1), (0, 3, 1), (3, 7, 1), (7, 2, 1), (1, 4, 1), (4, 6, 1), (6, 5, 1)]` (with `n = 8`, `source = 0`, `sink = 5`). Observe BFS pick `0 -> 1 -> 2 -> 5` first and get stuck at max flow `1` instead of `2` without the reverse edge `2 -> 1`!
2. In Step 1, flip the cut filter to `if not reachable[u] and reachable[v]` and compare `cut_capacity` against `max_flow`—the equality breaks immediately!
3. In Step 2, replace `set(pairs)` with `pairs` and print `cap[1][ro + 0]` before the loop—notice the duplicate pair `(0, 0)` inflates the edge capacity to `2`.

## Checklist

- [ ] You saw `max_flow: 23` equal `cut_capacity: 23` on the 6-node network.
- [ ] You observed the matching reduction return `3` on the duplicate-containing pair list.
- [ ] You completed all three break-and-observe edits and saw why reverse edges, cut direction, and deduplication matter.
