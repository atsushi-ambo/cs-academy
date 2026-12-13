def two_pc_decide(votes):
    raise NotImplementedError


def raft_handle_vote_request(
    current_term,
    voted_for,
    last_log_term,
    last_log_index,
    req_term,
    candidate_id,
    req_last_log_term,
    req_last_log_index,
):
    raise NotImplementedError


def raft_commit_index(match_indices, current_commit, log_terms, current_term):
    raise NotImplementedError
