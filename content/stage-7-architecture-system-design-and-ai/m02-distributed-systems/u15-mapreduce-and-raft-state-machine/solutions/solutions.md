# Solutions for Distributed Systems Labs: MapReduce and Raft

## `run_mapreduce`

Validate `num_reducers > 0`. Allocate `num_reducers` bucket dictionaries, map every document, and route each `(key, value)` pair deterministically using `sum(ord(c) for c in str(key)) % num_reducers` (avoiding Python's salted `hash()`). Sort keys within each bucket, invoke `reduce_fn(key, values)`, and return a dictionary sorted by key.

## `raft_handle_request_vote`

Copy `state` immediately with `dict(state)` to stay pure. Return `(new_state, False)` if `req["term"] < new_state["term"]`. If `req["term"] > new_state["term"]`, advance `term` and clear `voted_for = None` unconditionally. Finally, grant the vote (recording `voted_for = req["candidate_id"]`) only when `voted_for` is `None` or already equals `candidate_id` AND `(req["last_log_term"], req["last_log_index"]) >= (new_state["last_log_term"], new_state["last_log_index"])`.

## `raft_commit_index`

Return `current_commit` when `match_indices` is empty. Compute majority `quorum = len(match_indices) // 2 + 1` and scan 0-based index `n` downward from `len(log_terms) - 1` toward `current_commit + 1`. Skip entries whose term differs from `current_term` (Raft's Figure 8 rule), and return the highest `n` replicated on at least `quorum` servers.
