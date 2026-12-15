def sequence_participants(messages):
    seen = set()
    order = []
    for src, dst, _ in messages:
        for participant in (src, dst):
            if participant not in seen:
                seen.add(participant)
                order.append(participant)
    return order


def er_validation_errors(entities, relations):
    known = set(entities)
    valid_cards = {"1:1", "1:N", "N:1", "M:N"}
    errors = set()
    for left, card, right in relations:
        if left not in known:
            errors.add(f"unknown_entity:{left}")
        if right not in known:
            errors.add(f"unknown_entity:{right}")
        if card not in valid_cards:
            errors.add(f"invalid_cardinality:{card}")
    return sorted(errors)


def has_dependency_cycle(deps):
    state = {}

    def dfs(node):
        state[node] = 1
        for nxt in deps.get(node, []):
            nxt_state = state.get(nxt, 0)
            if nxt_state == 1:
                return True
            if nxt_state == 0 and dfs(nxt):
                return True
        state[node] = 2
        return False

    for node in deps:
        if state.get(node, 0) == 0 and dfs(node):
            return True
    return False
