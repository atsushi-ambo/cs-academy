# Negative-Weight Shortest Paths: Bellman-Ford and Floyd-Warshall

Once edge weights can go negative—think currency arbitrage, battery regeneration, or scheduling constraints—Dijkstra's greedy promise fails because discovering a negative edge later can shrink an already-"finalized" path. In MIT **6.006**, **Bellman-Ford** handles single-source shortest paths with negative weights and **negative cycles**, while **Floyd-Warshall** solves **all-pairs shortest paths** cleanly in O(V³) time.

## 1. Edge Relaxation and Bellman-Ford

Every shortest-path algorithm relies on one atomic operation called **edge relaxation**:

```text
if dist[u] + w < dist[v]:
    dist[v] = dist[u] + w
```

In plain English: *"If walking to `u` and then taking edge `(u, v, w)` beats our best known trip to `v`, update `dist[v]`."*

The **Bellman-Ford algorithm** simply relaxes *all* edges `V - 1` times:

```text
Pass 0 (init):  dist = [0, inf, inf, inf]
Edge order:     (2->3, +2), (1->2, +2), (0->1, +2)

After pass 1:   dist = [0,   2, inf, inf]   (1 edge settled)
After pass 2:   dist = [0,   2,   4, inf]   (2 edges settled)
After pass 3:   dist = [0,   2,   4,   6]   (V-1=3 edges settled!)
```

Why is `V - 1` always enough? Because in a graph with no negative cycles, no shortest path ever repeats a vertex, so every shortest path uses **at most `V - 1` edges**. Each full relaxation pass extends the guaranteed shortest path length by at least 1 edge!

**Early exit optimization:** If an entire pass relaxes zero edges, distances have already converged—you can `break` early.

## 2. Detecting Reachable Negative Cycles

A **negative cycle** is a directed loop whose edge weights sum to less than `0`. Walking around it repeatedly lets you drive path cost down toward `-∞`, so "shortest path" stops making sense.

After `V - 1` rounds, run **one extra check** (round `V`):
- If *any* reachable edge `(u, v, w)` still satisfies `dist[u] + w < dist[v]`, then a path of length `V` beat every path of length `<= V - 1`.
- By the pigeonhole principle, that path visited some vertex twice, forming a **negative cycle** reachable from `start`! Raise `ValueError`.

## 3. Detecting ANY Negative Cycle (The Super-Source Trick)

What if the graph contains a **disconnected component** with a negative cycle that cannot be reached from vertex `0`?

```text
   Component A          Component B (unreachable from 0!)
   (0) --5--> (1)       (2) <--(-1)-- (3)
                         |             ^
                         +----(-2)-----+
```

Initializing `dist = [inf] * n; dist[0] = 0` keeps `dist[2]` and `dist[3]` stuck at `inf`, completely missing Component B!

The trick is a virtual **super-source** `S` with a `0`-weight edge to every vertex `0..n-1`. Equivalently, simply initialize:

```python
dist = [0] * n
```

Every vertex now starts at finite distance `0`! After `n - 1` relaxation rounds, check whether any edge can still relax—if yes, *some* negative cycle exists somewhere in the graph (even a single **self-loop** `(u, u, -1)`).

## 4. Floyd-Warshall: All-Pairs Shortest Paths

When you need the shortest distance between **every** pair `(i, j)`, Floyd-Warshall updates an `n × n` **adjacency matrix** using dynamic programming over the set of allowed **intermediate vertices** `{0, ..., k}`:

```text
dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
```

```python
for k in range(n):
    for i in range(n):
        if dist[i][k] == inf:
            continue
        for j in range(n):
            if dist[k][j] == inf:
                continue
            candidate = dist[i][k] + dist[k][j]
            if candidate < dist[i][j]:
                dist[i][j] = candidate
```

Three subtle details matter in real implementations:
1. **`k` must be the outermost loop.** Putting `k` inside `(i, j)` fails to chain paths that use multiple intermediate vertices.
2. **Parallel edges and self-loops**: When loading edges into `dist`, always use `if w < dist[u][v]: dist[u][v] = w` so a worse duplicate edge never overwrites a better edge, and a negative self-loop `(u, u, -1)` overwrites `0` with `-1`.
3. **Negative cycle check**: After the triple loop, a negative cycle exists iff some diagonal cell satisfies **`dist[i][i] < 0`**.

## Algorithm Comparison

| Algorithm | Negative edges? | Negative cycle check? | Scope | Time |
| --- | --- | --- | --- | --- |
| Dijkstra (min-heap) | No | No | Single-source | O((V + E) log V) |
| Bellman-Ford | Yes | Yes | Single-source | O(V · E) |
| Floyd-Warshall | Yes | Yes (`dist[i][i] < 0`) | All-pairs | O(V³) |

## Common Mistakes to Watch Out For

1. **Forgetting `dist[u] != float("inf")` in single-source Bellman-Ford**: Even though `inf + w == inf` in Python, checking `dist[u] != inf` guards against unnecessary arithmetic and makes unreachable components crystal clear.
2. **Running only `n - 2` relaxation passes**: Fails when a simple path of `n - 1` edges appears in reverse edge order.
3. **Overwriting `dist[u][v]` blindly with `w` in Floyd-Warshall**: Breaks when there are **parallel edges** (e.g., `(0, 1, 10)` after `(0, 1, 2)`) or positive **self-loops** `(0, 0, 5)` overwriting the diagonal `0`.
4. **Putting `k` as the innermost loop in Floyd-Warshall**: Only discovers single-hop detours instead of full multi-hop shortest paths.

## ポイント要約（日本語）

- **負辺とDijkstraの限界**：負の重みを持つ辺があると「確定済みの距離が後からもっと短くなり得る」ため、Dijkstra法は正しく動作しない。
- **ベルマン-フォード法**：全辺の緩和を **V - 1 回**繰り返すことで、負辺を含んでも単一始点最短路が求まる。**V 回目**にもまだ緩和できる辺があれば、始点から到達可能な**負閉路（negative cycle）**が存在する。
- **非連結成分の負閉路検出**：`dist = [0] * n` と初期化する**超始点（super-source）**テクニックを使えば、始点0から到達できない成分にある負閉路や自己ループも確実に検出できる。
- **ワーシャル-フロイド法**：経由頂点 `k` のループを必ず**最外ループ**にして全点対距離を更新する。平行辺や自己ループは `if w < dist[u][v]:` で最小値を採用し、終了後に対角成分 `dist[i][i] < 0` が1つでもあれば負閉路ありと判定する。
