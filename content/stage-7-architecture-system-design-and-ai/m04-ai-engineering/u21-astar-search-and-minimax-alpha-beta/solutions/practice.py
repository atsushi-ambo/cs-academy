def astar_grid(grid, start, goal):
    """Find a shortest 4-neighbor path in a 2D grid using A* search."""
    import heapq

    if not grid or not grid[0]:
        return []
    rows = len(grid)
    cols = len(grid[0])
    sr, sc = start
    gr, gc = goal
    if not (0 <= sr < rows and 0 <= sc < cols and 0 <= gr < rows and 0 <= gc < cols):
        return []
    if grid[sr][sc] == 1 or grid[gr][gc] == 1:
        return []
    if start == goal:
        return [start]

    def manhattan(cell):
        return abs(cell[0] - gr) + abs(cell[1] - gc)

    pq = [(manhattan(start), 0, start)]
    best_g = {start: 0}
    parent = {}

    while pq:
        _, g, node = heapq.heappop(pq)
        if g > best_g.get(node, float("inf")):
            continue
        if node == goal:
            path = []
            cur = goal
            while cur is not None:
                path.append(cur)
                cur = parent.get(cur)
            path.reverse()
            return path
        r, c = node
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                nxt = (nr, nc)
                ng = g + 1
                if ng < best_g.get(nxt, float("inf")):
                    best_g[nxt] = ng
                    parent[nxt] = node
                    heapq.heappush(pq, (ng + manhattan(nxt), ng, nxt))
    return []


def minimax_value(tree, maximizing):
    """Compute the minimax value of a nested game tree."""
    if isinstance(tree, (int, float)) and not isinstance(tree, bool):
        return tree
    if not isinstance(tree, list) or not tree:
        raise ValueError("tree must be a number or non-empty list")
    values = [minimax_value(child, not maximizing) for child in tree]
    return max(values) if maximizing else min(values)


def alphabeta_count(tree, maximizing):
    """Run left-to-right alpha-beta pruning on a nested game tree."""
    leaves = 0

    def search(node, is_max, alpha, beta):
        nonlocal leaves
        if isinstance(node, (int, float)) and not isinstance(node, bool):
            leaves += 1
            return node
        if not isinstance(node, list) or not node:
            raise ValueError("tree must be a number or non-empty list")
        if is_max:
            value = float("-inf")
            for child in node:
                child_val = search(child, False, alpha, beta)
                if child_val > value:
                    value = child_val
                if value > alpha:
                    alpha = value
                if alpha >= beta:
                    break
            return value
        value = float("inf")
        for child in node:
            child_val = search(child, True, alpha, beta)
            if child_val < value:
                value = child_val
            if value < beta:
                beta = value
            if alpha >= beta:
                break
        return value

    root_value = search(tree, maximizing, float("-inf"), float("inf"))
    return (root_value, leaves)
