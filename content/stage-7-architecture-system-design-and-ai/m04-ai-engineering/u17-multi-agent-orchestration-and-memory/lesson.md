# Multi-agent orchestration, memory, and human-in-the-loop

## Why this matters

Splitting a complex workflow across specialized agents—planner, researcher, coder, reviewer—keeps
prompts focused, but introduces three production failure modes: agents bounce tasks in infinite
ping-pong loops, long-running trajectories overflow the context window, and autonomous tool calls
execute irreversible side effects before anyone checks them.

## Bounded handoffs, memory compaction, and HITL gates

```text
handoff request ──> [hop & visit budget check] ──> [memory compaction within token budget]
                                                           │
                                                           v
                     resume checkpoint <── [HITL approval gate] <── proposed tool call
```

- **Handoff budgets**: Track the agent trace, reject self-handoffs, cap total hops (`max_hops`), and cap per-agent visits (`max_agent_visits`) to break ping-pong cycles deterministically.
- **Memory compaction**: Keep the newest **episodic memory** events verbatim up to `recent_keep`, promote durable preferences/facts into versioned **semantic memory**, and drop stale raw logs so total tokens stay inside budget.
- **Human-in-the-loop (HITL)**: Auto-approve read-only or low-value actions; pause high-risk writes, deletes, or external transfers at a **checkpoint** until a human approves or rejects.

## Example

```python
trace = ["triage", "billing", "triage"]
target = "billing"
allowed = len(trace) < 6 and trace.count(target) < 2 and trace[-1] != target
print("Handoff allowed:", allowed)  # True (billing visited 1 time so far)
```

If `"billing"` bounces back to `"triage"` a third time, the per-agent visit limit triggers and
halts the loop safely.

## Common mistakes

- Passing an unbounded message history across every agent handoff, diluting attention and spiking cost.
- Letting stale memory updates overwrite newer versioned semantic facts or keeping retracted values.
- Re-running an entire multi-step plan from step 0 after a human approves a checkpoint, duplicating earlier side effects.

## At work

Assign every agent run an explicit `max_hops` and `token_budget`, persist checkpoints before every
external mutation, and fail closed (`pending_approval`) on unrecognized or high-risk action kinds.

## Summary

Combine bounded handoff budgets, versioned episodic-to-semantic memory compaction, and checkpointed
HITL approval gates so multi-agent workflows stay finite, coherent, and safe in production.

### Model answer

Bounded handoff budgets (`max_hops` and per-agent visit caps) stop ping-pong delegation loops
before token spend explodes. Episodic-to-semantic memory compaction preserves only the newest raw
turns alongside deduplicated, versioned facts so long workflows stay inside the context budget.
Checkpointed HITL approval gates pause high-risk or irreversible actions until a human approves,
then resume from the saved step index without duplicating already-completed side effects.
