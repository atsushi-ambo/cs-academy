def route_handoff(trace, target_agent, max_hops=6, max_agent_visits=2):
    raise NotImplementedError


def compact_memory(episodic_events, semantic_facts, token_budget, recent_keep=2):
    raise NotImplementedError


def evaluate_hitl_gate(action, auto_write_limit=100.0, approval=None):
    raise NotImplementedError
