def edmonds_karp_max_flow(n, edges, source, sink):
    """Return the integer maximum flow from source to sink using Edmonds-Karp.

    edges is an iterable of directed triples (u, v, cap) with cap >= 0.
    Parallel edges between the same (u, v) should have their capacities summed.
    Self-loops (u == v) and zero-capacity edges should be ignored.
    If source == sink or n <= 0, return 0.
    """
    raise NotImplementedError("Implement edmonds_karp_max_flow")


def max_bipartite_matching(left_count, right_count, pairs):
    """Return the maximum cardinality bipartite matching size.

    pairs is an iterable of (u, v) with 0 <= u < left_count and 0 <= v < right_count.
    Duplicate pairs represent the same edge and must be deduplicated.
    Solve by reducing to unit-capacity max flow with a super-source and super-sink.
    """
    raise NotImplementedError("Implement max_bipartite_matching")


def min_cut_edges(n, edges, source, sink):
    """Return the sorted unique list of directed (u, v) edges crossing the min S-T cut.

    Compute the residual graph after running Edmonds-Karp max flow from source to sink.
    Let S be the vertices reachable from source using residual edges with capacity > 0,
    and let T be all other vertices. Return sorted unique original (u, v) edges with
    cap > 0, u != v, u in S, and v in T.
    If source == sink or n <= 0, return [].
    """
    raise NotImplementedError("Implement min_cut_edges")
