def bellman_ford(n, edges, start):
    """Compute single-source shortest paths in a directed graph with possible negative weights.

    Args:
        n: Number of vertices labeled 0..n-1.
        edges: Sequence of directed edges (u, v, w).
        start: Starting vertex index.

    Returns:
        List of length n with shortest distances from start (float("inf") if unreachable).

    Raises:
        ValueError: If a negative-weight cycle is reachable from start.
    """
    raise NotImplementedError("Implement bellman_ford")


def has_negative_cycle(n, edges):
    """Return True if a directed graph with n vertices (0..n-1) contains any negative cycle.

    Must detect negative cycles in all components, including those disconnected from node 0
    and negative self-loops (u, u, w) with w < 0.
    """
    raise NotImplementedError("Implement has_negative_cycle")


def floyd_warshall(n, edges):
    """Compute all-pairs shortest paths for a directed graph with n vertices (0..n-1).

    Returns:
        n x n matrix where entry [i][j] is the shortest distance from i to j
        (0 on the diagonal, float("inf") if unreachable).

    Raises:
        ValueError: If the graph contains any negative-weight cycle.
    """
    raise NotImplementedError("Implement floyd_warshall")
