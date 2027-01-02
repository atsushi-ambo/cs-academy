# Terminal Lab: A* vs Dijkstra & Minimax vs Alpha-Beta

ターミナルで `python3` を使い、(1) ヒューリスティックの有無で展開ノード数がどれだけ変わるか、(2) 手の並び順で Alpha-Beta の葉評価数がどれだけ減るかを実測します。

## Step 1: Compare Dijkstra (h=0) vs A* (Manhattan)

```sh
python3 - <<'EOF'
import heapq

grid = [[0] * 15 for _ in range(15)]
for r in range(3, 12):
    grid[r][8] = 1
grid[7][8] = 0

def search(use_h):
    start, goal = (7, 1), (7, 13)
    h = (lambda p: abs(p[0] - goal[0]) + abs(p[1] - goal[1])) if use_h else (lambda p: 0)
    pq = [(h(start), 0, start)]
    best = {start: 0}
    expanded = 0
    while pq:
        _, g, (r, c) = heapq.heappop(pq)
        if g > best[(r, c)]:
            continue
        expanded += 1
        if (r, c) == goal:
            return g, expanded
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < 15 and 0 <= nc < 15 and grid[nr][nc] == 0:
                ng = g + 1
                if ng < best.get((nr, nc), float("inf")):
                    best[(nr, nc)] = ng
                    heapq.heappush(pq, (ng + h((nr, nc)), ng, (nr, nc)))
    return -1, expanded

print("Dijkstra (h=0):   ", search(False))
print("A* (Manhattan):   ", search(True))
EOF
```

期待される観察ポイント:
- どちらも最短距離 `12` を返します。
- `expanded`（展開セル数）は、Dijkstra が `139` セルなのに対し A* はわずか `13` セルと 10 分の 1 以下に激減します。

## Step 2: Compare leaf evaluations for Minimax vs Alpha-Beta

```sh
python3 - <<'EOF'
def run_ab(tree, prune=True):
    leaves = 0
    def search(node, is_max, alpha, beta):
        nonlocal leaves
        if isinstance(node, (int, float)) and not isinstance(node, bool):
            leaves += 1
            return node
        if is_max:
            val = float("-inf")
            for c in node:
                val = max(val, search(c, False, alpha, beta))
                alpha = max(alpha, val)
                if prune and alpha >= beta:
                    break
            return val
        val = float("inf")
        for c in node:
            val = min(val, search(c, True, alpha, beta))
            beta = min(beta, val)
            if prune and alpha >= beta:
                break
        return val
    return search(tree, True, float("-inf"), float("inf")), leaves

good_order = [[5, 9, 7], [2, 8, 6], [4, 1, 3]]
bad_order = [[4, 1, 3], [2, 8, 6], [5, 9, 7]]
print("No pruning:       ", run_ab(good_order, prune=False))
print("Alpha-Beta (good):", run_ab(good_order, prune=True))
print("Alpha-Beta (bad): ", run_ab(bad_order, prune=True))
EOF
```

## Step 3: 壊して観察する（Break and observe）

1. Step 1 で `h` を `10 * (abs(p[0] - goal[0]) + abs(p[1] - goal[1]))`（過大評価）に変えて再実行してください。`expanded` はさらに減る一方、最短性を保証しない危険なヒューリスティックになっていることを確認します（別の迂回マップで実際に最短距離より長い答えが出る場合があります）。
2. Step 2 の `if prune and alpha >= beta:` を一時的に `if prune and alpha > beta:` に変え、さらに `tree = [[5, 5], [5, 9]]` で葉評価数がどう増えるか観察してください。
3. Step 2 で `good_order` の各サブリスト内の要素順を逆順にして、同じ値 `5` のまま葉評価数がいくつに増えるか確認してください。

## Checklist

- [ ] A* と Dijkstra が同じ最短距離 `12` を返しつつ、A* の展開セル数が `139` から `13` に激減することを確認した。
- [ ] Alpha-Beta 枝刈りが Minimax と同じ値 `5` を返しつつ、`leaves` が `9` から減ることを確認した。
- [ ] 手の並び順（`good_order` vs `bad_order`）によって枝刈り効率が大きく変わることを観察した。
- [ ] 「壊して観察する」で過大評価ヒューリスティックと境界条件の違いを確かめた。
