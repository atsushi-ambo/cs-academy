def run_mapreduce(docs, map_fn, reduce_fn, num_reducers):
    """Run a deterministic single-process MapReduce pipeline."""
    if num_reducers <= 0:
        raise ValueError("num_reducers must be positive")

    buckets = [{} for _ in range(num_reducers)]
    for doc in docs:
        for key, value in map_fn(doc):
            bucket_idx = sum(ord(c) for c in str(key)) % num_reducers
            buckets[bucket_idx].setdefault(key, []).append(value)

    reduced = {}
    for bucket in buckets:
        for key in sorted(bucket):
            reduced[key] = reduce_fn(key, bucket[key])

    return {key: reduced[key] for key in sorted(reduced)}


def raft_handle_request_vote(state, req):
    """Pure state transition for Raft's RequestVote RPC."""
    new_state = dict(state)
    if req["term"] < new_state["term"]:
        return new_state, False

    if req["term"] > new_state["term"]:
        new_state["term"] = req["term"]
        new_state["voted_for"] = None

    can_vote = new_state["voted_for"] in (None, req["candidate_id"])
    candidate_log = (req["last_log_term"], req["last_log_index"])
    local_log = (new_state["last_log_term"], new_state["last_log_index"])

    if can_vote and candidate_log >= local_log:
        new_state["voted_for"] = req["candidate_id"]
        return new_state, True

    return new_state, False


def raft_commit_index(match_indices, current_commit, log_terms, current_term):
    """Compute the leader's new Raft commit index (0-based log indexing)."""
    if not match_indices:
        return current_commit

    quorum = len(match_indices) // 2 + 1
    for n in range(len(log_terms) - 1, current_commit, -1):
        if n < 0:
            break
        if log_terms[n] != current_term:
            continue
        replicated = sum(1 for match in match_indices if match >= n)
        if replicated >= quorum:
            return n

    return current_commit
