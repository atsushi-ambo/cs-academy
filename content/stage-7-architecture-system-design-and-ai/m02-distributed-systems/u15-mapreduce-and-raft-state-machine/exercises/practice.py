def run_mapreduce(docs, map_fn, reduce_fn, num_reducers):
    """Run a deterministic single-process MapReduce pipeline.

    Steps:
        1. Call ``map_fn(doc)`` for each doc, yielding ``(key, value)`` pairs.
        2. Partition each pair into bucket
           ``sum(ord(c) for c in str(key)) % num_reducers``.
           (Do NOT use Python's randomized ``hash()``.)
        3. Sort keys within each bucket, group values into a list per key, and
           call ``reduce_fn(key, values)``.
        4. Return a dict ``{key: reduced_value}`` sorted by key.

    Raises:
        ValueError: If ``num_reducers <= 0``.
    """
    raise NotImplementedError("Implement run_mapreduce")


def raft_handle_request_vote(state, req):
    """Pure state transition for Raft's RequestVote RPC.

    Args:
        state: dict with keys ``term``, ``voted_for``, ``last_log_term``,
               and ``last_log_index``. Must NOT be mutated.
        req: dict with keys ``term``, ``candidate_id``, ``last_log_term``,
             and ``last_log_index``.

    Returns:
        Tuple ``(new_state_dict, granted_bool)`` obeying:
          - Reject if ``req["term"] < state["term"]``.
          - If ``req["term"] > state["term"]``, adopt ``req["term"]`` and
            reset ``voted_for = None`` (even if the vote is denied).
          - Grant only when ``voted_for in (None, req["candidate_id"])`` AND
            ``(req["last_log_term"], req["last_log_index"]) >=
            (state["last_log_term"], state["last_log_index"])``.
    """
    raise NotImplementedError("Implement raft_handle_request_vote")


def raft_commit_index(match_indices, current_commit, log_terms, current_term):
    """Compute the leader's new Raft commit index (0-based log indexing).

    Args:
        match_indices: Sequence of highest replicated 0-based log indices for
                       every server in the cluster (including the leader).
                       Use ``-1`` for servers with no replicated entries.
        current_commit: Leader's current commit index (0-based, or ``-1``).
        log_terms: Sequence indexed directly by 0-based log index holding the
                   term of each log entry.
        current_term: The leader's current term.

    Returns:
        Highest ``N > current_commit`` replicated on a majority
        (``> len(match_indices) // 2``) with ``log_terms[N] == current_term``,
        or ``current_commit`` if no such index exists.
    """
    raise NotImplementedError("Implement raft_commit_index")
