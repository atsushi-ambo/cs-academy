# Network Flow and Bipartite Matching: Edmonds-Karp and Min-Cut (MIT 6.046)

How do logistics planners maximize cargo moving through a rail network, or how do scheduling systems pair applicants with open shifts? Both questions reduce to one classic idea from MIT 6.046: **maximum flow** on a directed **flow network**.

## 1. Flow Networks and Conservation Rules

A **flow network** is a directed graph `G = (V, E)` with a **source** vertex `s`, a **sink** vertex `t`, and a non-negative **capacity** `c(u, v) >= 0` on each directed edge `(u, v)`.

```text
          cap = 10            cap = 4
       +-----------> [ 1 ] ------------+
       |                               |
  [0] -+                               +--> [3]
 (s)   |                               |    (t)
       +-----------> [ 2 ] ------------+
          cap = 5             cap = 8
```

A valid flow `f(u, v)` must satisfy two invariants:
1. **Capacity constraint**: `0 <= f(u, v) <= c(u, v)` on every edge.
2. **Flow conservation**: for every vertex `v` other than `s` and `t`, the sum of flow entering `v` equals the sum leaving `v`.

Input normalization matters in real code:
- **Parallel edges** (multiple directed edges with the same `(u, v)`) add their capacities together.
- **Self-loops** `(u, u)` carry flow nowhere useful and should be ignored.
- **Zero-capacity edges** cannot carry flow and should be skipped.
- If `s == t` or `n <= 0`, max flow is `0` (and min-cut edge list is `[]`).

## 2. Residual Graphs and Reverse Edges

A greedy algorithm that permanently locks in its first path gets trapped easily. Look at this diamond with a middle bridge `(1, 2)` of capacity `1`:

```text
           100             100
      +---------> [ 1 ] ---------+
      |             |            v
     [0]          1 |           [3]
      |             v            ^
      +---------> [ 2 ] ---------+
           100             100
```

Suppose the first path chooses `0 -> 1 -> 2 -> 3` with **bottleneck capacity** `1`. Now we have sent `1` unit of flow, and `(1, 2)` is full. Without a way to undo that choice, you might think flow is stuck—or bounce back and forth across `(1, 2)` one unit at a time for 200 iterations!

The **residual graph** solves undoing cleanly. Whenever we push `b` units along `(u, v)`:
- Forward residual capacity drops: `cap[u][v] -= b`
- **Reverse edge** residual capacity grows: `cap[v][u] += b`

Think of `cap[v][u]` as an *undo budget*: pushing flow along `v -> u` in the residual graph cancels previously sent flow along `u -> v` and frees it to take a different route. Any path from `s` to `t` using only edges with `cap[u][v] > 0` is called an **augmenting path**.

## 3. Edmonds-Karp: Shortest Augmenting Paths with BFS

General Ford-Fulkerson leaves the choice of augmenting path unspecified. On pathological capacities, DFS can alternate across a small bridge millions of times.

The **Edmonds-Karp algorithm** makes one tiny, decisive upgrade: **always run BFS (`collections.deque`) in the residual graph** to pick an augmenting path with the *fewest edges*.

| Property | Arbitrary Ford-Fulkerson | Edmonds-Karp (BFS) |
| --- | --- | --- |
| Path selection | Any `s -> t` path | Fewest-edge `s -> t` path |
| Termination on huge caps | `O(E * F*)` (can be slow) | `O(V * E^2)` (always polynomial) |
| Handles reverse edges | Yes | Yes |
| Implementation size | Small | Small (standard BFS loop) |

In the diamond above, BFS immediately finds `0 -> 1 -> 3` (length 2, bottleneck `100`) and `0 -> 2 -> 3` (length 2, bottleneck `100`)—finishing in just **2 augmentations** instead of 200!

### Worked Trace on the 4-Node Pipe Network

Using `edges = [(0, 1, 10), (0, 2, 5), (1, 3, 4), (2, 3, 8)]`, `source = 0`, `sink = 3`:

| Step | BFS augmenting path | Bottleneck | Total flow | Saturated forward edges |
| --- | --- | ---: | ---: | --- |
| 1 | `0 -> 1 -> 3` | `min(10, 4) = 4` | 4 | `(1, 3)` |
| 2 | `0 -> 2 -> 3` | `min(5, 8) = 5` | 9 | `(0, 2)`, `(1, 3)` |
| 3 | BFS from `0` stops | — | 9 | Reachable `S = {0, 1}`, `T = {2, 3}` |

## 4. Max-Flow Min-Cut Theorem

An **S-T cut** partitions the vertices into two disjoint sets `S` (containing `s`) and `T` (containing `t`). The capacity of the cut is the sum of capacities of original directed edges `(u, v)` with `u in S` and `v in T`.

The **Max-Flow Min-Cut Theorem** states that the maximum flow value equals the capacity of the **minimum cut**. Even better, Edmonds-Karp hands us the minimum cut for free:

1. Run Edmonds-Karp until BFS can no longer reach `t`.
2. Run one final BFS from `s` over edges with remaining residual capacity `cap[u][v] > 0` to mark set `S`.
3. Every original directed edge `(u, v)` with `u in S` and `v in T` (`cap > 0`, `u != v`) crosses the minimum cut and is guaranteed to be completely saturated.

In our worked trace: `S = {0, 1}`, `T = {2, 3}`. The crossing edges are `(0, 2)` (cap 5) and `(1, 3)` (cap 4). Their capacity sum is `5 + 4 = 9`, which matches max flow `9`. Note that any original edge directed from `T` back into `S` (like `(2, 1)`) is **not** part of the `S -> T` cut.

## 5. Reducing Bipartite Matching to Max Flow

In a **bipartite graph**, vertices split into a left set `L` and a right set `R`, with edges only between `L` and `R`. A **maximum matching** picks the largest set of edges such that no two chosen edges share a vertex.

```text
               1                1                1
          +-------> [ L0 ] ----------+------> [ R0 ] -------+
          |                          |                      v
  [source]          ...            pairs        ...       [sink]
          |                          |                      ^
          +-------> [ L1 ] ----------+------> [ R1 ] -------+
               1                1                1
```

Reduction rules:
- Create `source = 0`.
- Left vertices map to `1 .. left_count`.
- Right vertices map to `1 + left_count .. left_count + right_count`.
- Create `sink = 1 + left_count + right_count`.
- Add capacity-`1` edges: `source -> L_u`, `R_v -> sink`, and each **deduplicated** valid pair `(u, v)` as `L_u -> R_v`.

Because every capacity is integer `1`, the **integrality theorem** guarantees that the optimal max flow assigns `0` or `1` to every edge, and the total flow equals the exact maximum matching size.

## 6. Common Mistakes to Watch Out For

1. **Forgetting `cap[v][u] += b`**: Leaving out the reverse edge prevents flow cancellation, breaking both max flow and min-cut reachability.
2. **Overwriting parallel edges**: Writing `cap[u][v] = c` discards earlier parallel edges instead of summing them with `cap[u].get(v, 0) + c`.
3. **Not deduplicating bipartite pairs**: Adding duplicate `(u, v)` pairs increases capacity from `1` to `2+`, breaking the unit-capacity matching reduction (if `source -> u` and `v -> sink` weren't tight) or leaving misleading residual edges.
4. **Including `T -> S` edges in the min cut**: Always check `reachable[u] and not reachable[v]`. Edges entering `S` from `T` do not contribute to the forward cut capacity.
5. **Forgetting `u == v` self-loops or `source == sink`**: Guard both before building the residual graph or running BFS.

## ポイント要約（日本語）

- **フローネットワーク**：各辺に方向と非負の上限量（容量）を持つ有向グラフ。容量制約とフロー保存則（始点・終点以外で流入量 = 流出量）を守る。
- **残余グラフと逆辺**：増加道にボトルネック容量 `b` を流すたび、順辺を `-b`、逆辺を `+b` 更新する。逆辺は「以前に流したフローを取り消して再配分する権利」を表す。
- **エドモンズ-カープ法**：残余グラフ上で毎回 **BFS** を使って辺数最小の増加道を選ぶことで、容量の値に依存しない多項式時間 `O(V E^2)` を保証する。
- **最大流最小カット定理**：終了後に始点 `s` から残余容量 `> 0` の辺だけ辿って到達できる集合 `S` を求めると、`S -> T`（`u in S, v not in S`）を横切る元の有向辺が最小カットとなり、その容量和は最大フローと一致する。
- **二部グラフ最大マッチング**：超始点 `s`・超終点 `t` を追加し、すべての辺容量を `1` に設定して最大フローを解くだけで求まる（重複ペアは必ず `set` で除去する）。
