def astar_grid(grid, start, goal):
    """Find a shortest 4-neighbor path in a 2D grid using A* search.

    grid is a 2D list of 0 (open) and 1 (wall). Moves cost 1 in the four
    cardinal directions (up, down, left, right) with Manhattan heuristic.
    Return the shortest path as a list of (r, c) tuples including start
    and goal, or [] if unreachable or if start/goal are invalid or blocked.
    """
    raise NotImplementedError("Implement astar_grid")


def minimax_value(tree, maximizing):
    """Compute the minimax value of a nested game tree.

    tree is either an int/float leaf (not bool) or a non-empty list of
    child subtrees. Return the optimal value from the root player's
    perspective (maximizing=True maximizes, maximizing=False minimizes).
    """
    raise NotImplementedError("Implement minimax_value")


def alphabeta_count(tree, maximizing):
    """Run left-to-right alpha-beta pruning on a nested game tree.

    Same tree format as minimax_value. Return (value, leaf_evaluations)
    where value equals the minimax value and leaf_evaluations counts how
    many leaf nodes were actually inspected.
    """
    raise NotImplementedError("Implement alphabeta_count")
