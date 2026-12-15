# Hands-on · test 2PC voting and Raft quorum commit

This is optional. Run a small Python script in your terminal to inspect 2PC unanimous voting and Raft's majority commit rule.

```sh
python3 - <<'EOF'
# 1. Two-Phase Commit
for label, votes in [
    ("all yes", {"s1": "YES", "s2": "YES", "s3": "YES"}),
    ("one timeout", {"s1": "YES", "s2": "YES", "s3": "TIMEOUT"}),
]:
    dec = "COMMIT" if votes and all(v == "YES" for v in votes.values()) else "ABORT"
    print(f"2PC ({label}): {dec}")

# 2. Raft commit index in a 5-node cluster (2 nodes down at index 0)
log_terms = [0, 1, 2, 2]
match_indices = [3, 3, 3, 0, 0]
quorum = len(match_indices) // 2 + 1
commit = 0
for n in range(len(log_terms) - 1, commit, -1):
    if log_terms[n] == 2 and sum(m >= n for m in match_indices) >= quorum:
        commit = n
        break
print("Raft commit with 2 nodes down:", commit)
EOF
```

Expect:

```text
2PC (all yes): COMMIT
2PC (one timeout): ABORT
Raft commit with 2 nodes down: 3
```

- [ ] Run the script and note that 2PC aborts on a single timeout while Raft commits index 3 with 2 of 5 nodes completely offline.
- [ ] Change `match_indices` to `[3, 3, 0, 0, 0]` (3 nodes down) and verify Raft refuses to advance `commit` (no majority quorum).
- [ ] Explain why Raft cannot lose a committed entry even if the leader crashes immediately after committing index 3.
