def two_pc_decide(votes):
    if votes and all(vote == "YES" for vote in votes.values()):
        return "COMMIT"
    return "ABORT"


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
    if req_term < current_term:
        return False, current_term, voted_for
    term = current_term
    voted = voted_for
    if req_term > current_term:
        term = req_term
        voted = None
    up_to_date = (req_last_log_term, req_last_log_index) >= (last_log_term, last_log_index)
    if voted in (None, candidate_id) and up_to_date:
        return True, term, candidate_id
    return False, term, voted


def raft_commit_index(match_indices, current_commit, log_terms, current_term):
    quorum = len(match_indices) // 2 + 1
    for n in range(len(log_terms) - 1, current_commit, -1):
        if log_terms[n] == current_term and sum(m >= n for m in match_indices) >= quorum:
            return n
    return current_commit
