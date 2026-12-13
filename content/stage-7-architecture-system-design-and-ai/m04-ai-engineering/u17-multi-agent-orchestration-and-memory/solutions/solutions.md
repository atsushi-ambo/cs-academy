# Solutions

## `route_handoff`

Checking `max_hops`, immediate self-handoffs (`trace[-1] == target_agent`), and per-agent visit
limits before appending `target_agent` prevents runaway ping-pong loops in O(len(trace)) time
without mutating the caller's list.

## `compact_memory`

Iterating `episodic_events[-recent_keep:]` from newest to oldest prioritizes the latest context
within `token_budget`, then reverses to restore chronological order. Packing `semantic_facts` into
remaining tokens keeps long-term facts bounded in O(|episodic| + |semantic|) time.

## `evaluate_hitl_gate`

Read-only actions and writes within `auto_write_limit` execute immediately without checkpointing.
High-value writes, deletes, external transfers, and any unrecognized action kinds fail closed to
`pending_approval` until a human sets `approval` to `"approved"` or `"rejected"`.

## Next practice

- Add a cooldown window so an agent can revisit only after other agents make progress
- Evict lower-priority semantic facts when a newer high-priority episodic turn arrives
- Include an expiration timestamp on human approval tokens so stale approvals cannot execute later
