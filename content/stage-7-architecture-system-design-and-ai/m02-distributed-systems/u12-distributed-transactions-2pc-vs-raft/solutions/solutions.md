# Solutions

## `two_pc_decide`

Checking `bool(votes)` and `all(vote == "YES" for vote in votes.values())` enforces 2PC's unanimous prepare requirement.
For `p` participants, time is O(p) and space is O(1).

## `raft_handle_vote_request`

Rejecting `req_term < current_term` blocks stale candidates; advancing `term` and clearing `voted` on `req_term > current_term` starts a new election term; tuple comparison `(req_last_log_term, req_last_log_index) >= (last_log_term, last_log_index)` implements Raft's log up-to-date rule.
Runs in O(1) time and O(1) space.

## `raft_commit_index`

Scanning downward from the end of `log_terms` finds the highest entry from `current_term` replicated on at least `len(match_indices) // 2 + 1` nodes.
With `L` log entries and `N` cluster nodes, time is O(L * N) and extra space is O(1).

## Next practice

- Simulate Raft `AppendEntries` log consistency check (`prev_log_index`, `prev_log_term`)
- Model a 2PC coordinator recovery log that replays committed vs aborted decisions after restart
- Implement pre-vote in Raft to avoid disrupting a healthy leader when a partitioned node reconnects
