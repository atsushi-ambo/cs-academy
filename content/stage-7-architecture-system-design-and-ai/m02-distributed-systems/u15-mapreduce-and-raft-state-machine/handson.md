# Terminal Lab: MapReduce Shuffle and Raft Elections

Use `python3` in your terminal to run a deterministic MapReduce word count, observe why built-in `hash()` diverges across processes, and probe Raft's RequestVote and Figure 8 rules.

## Step 1: Run deterministic MapReduce and compare `PYTHONHASHSEED`

```sh
python3 - <<'EOF'
def run_mapreduce(docs, map_fn, reduce_fn, num_reducers):
    buckets = [{} for _ in range(num_reducers)]
    for doc in docs:
        for k, v in map_fn(doc):
            b = sum(ord(c) for c in str(k)) % num_reducers
            buckets[b].setdefault(k, []).append(v)
    reduced = {}
    for bucket in buckets:
        for k in sorted(bucket):
            reduced[k] = reduce_fn(k, bucket[k])
    return {k: reduced[k] for k in sorted(reduced)}

docs = ["raft log quorum", "mapreduce shuffle raft", "quorum raft"]
result = run_mapreduce(
    docs,
    lambda d: [(w, 1) for w in d.split()],
    lambda k, vals: sum(vals),
    num_reducers=3,
)
print("word count:", result)
EOF
```

Now run Python twice with different hash seeds to see why built-in `hash()` is unsafe for shuffling:

```sh
PYTHONHASHSEED=1 python3 -c 'print("seed 1:", hash("raft") % 3)'
PYTHONHASHSEED=2 python3 -c 'print("seed 2:", hash("raft") % 3)'
```

## Step 2: Exercise Raft RequestVote and Figure 8 commit safety

```sh
python3 - <<'EOF'
def request_vote(state, req):
    ns = dict(state)
    if req["term"] < ns["term"]:
        return ns, False
    if req["term"] > ns["term"]:
        ns["term"] = req["term"]
        ns["voted_for"] = None
    cand = (req["last_log_term"], req["last_log_index"])
    mine = (ns["last_log_term"], ns["last_log_index"])
    if ns["voted_for"] in (None, req["candidate_id"]) and cand >= mine:
        ns["voted_for"] = req["candidate_id"]
        return ns, True
    return ns, False

def commit_index(match_indices, current_commit, log_terms, current_term):
    if not match_indices:
        return current_commit
    quorum = len(match_indices) // 2 + 1
    for n in range(len(log_terms) - 1, current_commit, -1):
        if log_terms[n] == current_term and sum(1 for m in match_indices if m >= n) >= quorum:
            return n
    return current_commit

follower = {"term": 2, "voted_for": "A", "last_log_term": 2, "last_log_index": 5}
print("stale high term:", request_vote(follower, {"term": 4, "candidate_id": "C", "last_log_term": 1, "last_log_index": 9}))
print("original intact:", follower)
print("fig8 blocked:   ", commit_index([3, 3, 2, 0, 0], 0, [1, 1, 2, 3], 3))
print("fig8 committed: ", commit_index([3, 3, 3, 0, 0], 0, [1, 1, 2, 3], 3))
EOF
```

## Step 3: 壊して観察する (Break and observe)

1. In Step 2, remove `log_terms[n] == current_term and` from `commit_index` and rerun. Observe that `fig8 blocked` jumps unsafely from `0` to `2`!
2. In Step 2, change `cand = (req["last_log_term"], req["last_log_index"])` to compare `last_log_index` first, and check what happens to the `stale high term` candidate with `(term=1, index=9)`!

## Checklist

- [ ] You saw `word count` return sorted totals with `raft: 3`.
- [ ] You confirmed `hash("raft") % 3` can change across `PYTHONHASHSEED` values.
- [ ] You observed Figure 8 break when `log_terms[n] == current_term` was removed.
