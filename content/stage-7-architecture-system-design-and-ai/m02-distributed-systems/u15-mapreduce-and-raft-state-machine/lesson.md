# Distributed Systems Labs: MapReduce Shuffle and Raft Elections

Distributed systems turn many fallible machines into one reliable computation. MIT 6.5840 (formerly 6.824) teaches this by building two landmark engines from scratch:
- **MapReduce** — deterministic batch processing with Map, Shuffle, and Reduce.
- **Raft** — fault-tolerant state-machine replication through leader election and majority commit.

In this unit you implement the pure, testable core functions behind both systems.

## 1. Deterministic MapReduce Pipeline

MapReduce breaks a large dataset into embarrassingly parallel chunks and coordinates them through one rule: **every intermediate value with the same key must land on the same reducer**.

```text
Docs: ["red fish", "blue fish"]
          |
          v  map_fn(doc)
Pairs: ("red",1), ("fish",1), ("blue",1), ("fish",1)
          |
          v  partitioner: sum(ord(c) for c in str(k)) % num_reducers
  +--------------+--------------+
  | Bucket 0     | Bucket 1     |
  | "blue": [1]  | "fish": [1,1]|
  |              | "red":  [1]  |
  +--------------+--------------+
          |
          v  sort keys per bucket + reduce_fn(k, values)
Output (sorted): {"blue": 1, "fish": 2, "red": 1}
```

Why **never** use Python's built-in `hash(key)` in a partitioner? Since Python 3.3, `hash()` is salted with a random secret per process (`PYTHONHASHSEED`) to prevent hash-DoS attacks. If two worker processes run `hash("fish") % 4`, they can disagree on which reducer owns `"fish"`, silently splitting counts across buckets and producing corrupted aggregates!

Using `sum(ord(c) for c in str(key)) % num_reducers` (or in production, SHA-256 / MurmurHash / FNV-1a) guarantees identical routing across processes, machines, and restarts.

## 2. Raft RequestVote RPC as a Pure State Transition

One secret to building bug-free consensus code is isolating protocol rules inside **pure state transitions** that never mutate their input dictionaries:

```text
(state, req)  --->  (new_state, granted)
```

For Raft's **RequestVote RPC**, check these four invariants in order:

1. **Stale term**: If `req["term"] < state["term"]`, return `(copy, False)` immediately.
2. **Newer term**: If `req["term"] > state["term"]`, update `new_state["term"] = req["term"]` and reset `new_state["voted_for"] = None` — *even if you later reject the vote because the log is stale!*
3. **Single vote per term (idempotent retries)**: The follower may vote only if `new_state["voted_for"] in (None, req["candidate_id"])`. Allowing the same `candidate_id` handles dropped vote-reply packets cleanly.
4. **Log up-to-date check (Raft §5.4.1)**: Compare tuples `(last_log_term, last_log_index)`. Term takes priority over length!

```text
Follower log: (term=2, index=10)
Candidate A:  (term=3, index=1)  -> (3, 1) >= (2, 10)  TRUE  (newer term wins!)
Candidate B:  (term=2, index=9)  -> (2, 9) >= (2, 10)  FALSE (same term, shorter log)
```

Why does **term** beat **length**? A stale partitioned leader can append uncommitted entries in an old term, making its log temporarily longer. Allowing it to win an election could overwrite committed entries from a newer term.

## 3. Leader Commit Index and the Figure 8 Safety Rule

In Raft, a leader holds `match_indices`: a list containing the highest **0-based** log index known to be replicated on every server (including the leader itself; `-1` means nothing replicated yet).

A naive rule would say: *"Commit any index replicated on a majority (`> N // 2`)."* Raft's famous **Figure 8** shows why that naive rule loses committed data!

```text
log_terms:      [1, 1, 2, 3]    (0-based indices 0, 1, 2, 3)
current_term:   3
match_indices:  [3, 3, 2, 0, 0]  (5 servers -> quorum = 5 // 2 + 1 = 3)

  index 3 (term 3): replicated on 2 servers [3, 3]       -> NO quorum
  index 2 (term 2): replicated on 3 servers [3, 3, 2]    -> quorum, BUT term 2 != 3!
  result: commit_index stays unchanged!
```

Once one more follower receives index `3` (`match_indices = [3, 3, 3, 0, 0]`), index `3` has **both** a majority AND `log_terms[3] == current_term`. Returning `3` commits index `3` **directly** and commits indices `0, 1, 2` **indirectly** forever.

## Common Implementation Traps

1. **Using Python's `hash()` to shard MapReduce keys**: Non-deterministic across processes; always use a deterministic hash function.
2. **Mutating `state` inside `raft_handle_request_vote`**: Always copy with `dict(state)` first so callers and unit tests can inspect old vs new state safely.
3. **Only bumping `term` when granting the vote**: Discovering a higher term must *always* advance `term` and clear `voted_for`, even when rejecting a candidate whose log is behind.
4. **Committing old-term entries by quorum**: Skipping `log_terms[n] == current_term` breaks Raft's Figure 8 safety property.

## ポイント要約（日本語）

- **MapReduceの決定的パーティショニング**：同じキーは必ず同じReducerへ送る必要がある。Pythonの組み込み `hash()` はプロセスごとにランダム化されるため使わず、`sum(ord(c) for c in str(k)) % num_reducers` のような**決定的ハッシュ**を使う。
- **Raftの純粋な状態遷移**：`RequestVote RPC` は入力 `state` を書き換えず `(new_state, granted)` を返す設計にするとテスト・検証が圧倒的に容易になる。
- **投票の4規則**：(1) 古いタームは拒否、(2) 新しいタームを見たら投票を拒否する場合でも必ず `term` 更新＆`voted_for = None`、(3) 同一タームでの再試行（同じ `candidate_id`）は許可、(4) ログ最新性は **`(last_log_term, last_log_index)` のタプル比較**でタームを長さより優先する。
- **図8の安全規則（Figure 8 rule）**：過半数（`len(match_indices) // 2 + 1`）に複製されていても、**`log_terms[n] == current_term`** を満たさない過去タームのエントリは直接コミットしない。現タームのエントリが過半数に達したとき、それ以前のエントリも間接的にコミットされる。
