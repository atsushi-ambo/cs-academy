# Terminal Lab: Bellman-Ford Passes and Floyd-Warshall Matrices

Use `python3` in your terminal to watch Bellman-Ford relax distances round by round, verify super-source negative-cycle detection, and compare Floyd-Warshall's matrix before and after each intermediate vertex `k`.

## Step 1: Watch Bellman-Ford relax reverse-ordered edges

```sh
python3 - <<'EOF'
inf = float("inf")
n = 4
edges = [(2, 3, 2), (1, 2, 2), (0, 1, 2)]
dist = [0, inf, inf, inf]
print("init:  ", dist)
for r in range(1, n):
    for u, v, w in edges:
        if dist[u] != inf and dist[u] + w < dist[v]:
            dist[v] = dist[u] + w
    print(f"pass {r}:", dist)
EOF
```

Expected output:

```text
init:   [0, inf, inf, inf]
pass 1: [0, 2, inf, inf]
pass 2: [0, 2, 4, inf]
pass 3: [0, 2, 4, 6]
```

## Step 2: Trace Floyd-Warshall matrix updates and diagonal cycle check

```sh
python3 - <<'EOF'
def fw(n, edges):
    inf = float("inf")
    d = [[inf] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        if w < d[u][v]:
            d[u][v] = w
    for k in range(n):
        for i in range(n):
            if d[i][k] == inf:
                continue
            for j in range(n):
                if d[k][j] == inf:
                    continue
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d

edges = [(0, 1, 3), (1, 2, -2), (2, 0, 4)]
mat = fw(3, edges)
for row in mat:
    print(row)
print("any neg diagonal:", any(mat[i][i] < 0 for i in range(3)))
EOF
```

## Step 3: 壊して観察する（Break and observe）

1. In Step 1, reverse `edges` to `[(0, 1, 2), (1, 2, 2), (2, 3, 2)]` and see how fast it converges (pass 1 finishes everything!).
2. In Step 2, change `(2, 0, 4)` to `(2, 0, -2)`. Rerun and inspect the diagonal entries (`mat[i][i]`)—every node in the negative cycle turns negative!
3. In Step 2, swap the loop order to `for i` -> `for j` -> `for k` on `edges = [(0, 1, 1), (1, 2, 1), (2, 3, 1)]` (`n = 4`). Notice how `d[0][3]` stays `inf`!

## Checklist

- [ ] You watched reverse-ordered edges take all `n - 1` passes to propagate.
- [ ] You verified the diagonal turning negative on a negative cycle.
- [ ] You observed why putting `k` as the innermost loop breaks Floyd-Warshall.
