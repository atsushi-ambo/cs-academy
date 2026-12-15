def route_handoff(trace, target_agent, max_hops=6, max_agent_visits=2):
    if (
        not isinstance(target_agent, str)
        or not target_agent.strip()
        or max_hops <= 0
        or max_agent_visits <= 0
    ):
        raise ValueError("invalid handoff policy")
    next_trace = list(trace)
    if len(trace) >= max_hops:
        return {"allowed": False, "reason": "max_hops_exceeded", "trace": next_trace}
    if trace and trace[-1] == target_agent:
        return {"allowed": False, "reason": "self_handoff", "trace": next_trace}
    if trace.count(target_agent) >= max_agent_visits:
        return {"allowed": False, "reason": "agent_visit_limit", "trace": next_trace}
    next_trace.append(target_agent)
    return {"allowed": True, "reason": "ok", "trace": next_trace}


def compact_memory(episodic_events, semantic_facts, token_budget, recent_keep=2):
    if token_budget < 0 or recent_keep < 0:
        raise ValueError("invalid memory budget")
    used = 0
    kept_episodic = []
    recent_slice = episodic_events[-recent_keep:] if recent_keep > 0 else []
    for event in reversed(recent_slice):
        tokens = event["tokens"]
        if used + tokens <= token_budget:
            kept_episodic.append(event)
            used += tokens
    kept_episodic.reverse()

    kept_semantic = []
    for fact in semantic_facts:
        tokens = fact["tokens"]
        if used + tokens <= token_budget:
            kept_semantic.append(fact)
            used += tokens

    return {
        "episodic": kept_episodic,
        "semantic": kept_semantic,
        "used_tokens": used,
        "dropped_episodic": len(episodic_events) - len(kept_episodic),
    }


def evaluate_hitl_gate(action, auto_write_limit=100.0, approval=None):
    if auto_write_limit < 0 or approval not in (None, "approved", "rejected"):
        raise ValueError("invalid gate input")
    kind = action["kind"]
    amount = action.get("amount", 0.0)
    if kind == "read":
        return {"decision": "execute", "checkpoint_required": False, "reason": "read_only"}
    if kind == "write" and amount <= auto_write_limit:
        return {"decision": "execute", "checkpoint_required": False, "reason": "within_auto_limit"}
    if approval == "approved":
        return {"decision": "execute", "checkpoint_required": True, "reason": "human_approved"}
    if approval == "rejected":
        return {"decision": "rejected", "checkpoint_required": True, "reason": "human_rejected"}
    return {
        "decision": "pending_approval",
        "checkpoint_required": True,
        "reason": "requires_human_approval",
    }
