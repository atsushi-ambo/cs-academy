def is_ancestor(parents, ancestor, tip):
    """
    Return True if ancestor equals tip or can be reached from tip by following parents.
    Else return False. parents maps commit IDs to lists of zero, one, or two parent IDs.
    Every parent ID and tip are keys. ancestor can be absent. There are no cycles.
    Keep parents unchanged. Visit each reached commit at most once.
    Example: is_ancestor({'A': [], 'B': ['A']}, 'A', 'B') returns True.
    Example: is_ancestor({'A': []}, 'Q', 'A') returns False.
    """
    pending = [tip]
    visited = {}
    while pending:
        commit = pending.pop()
        if commit == ancestor:
            return True
        if commit in visited:
            continue
        visited[commit] = True
        for parent in parents[commit]:
            pending.append(parent)
    return False


def merge_kind(current, incoming, from_current, from_incoming):
    """
    Return 'up-to-date' if incoming is reachable from current, including equality.
    Otherwise return 'fast-forward' if current is reachable from incoming.
    Else return 'three-way'. Each from_ list includes its own tip and all ancestors.
    These two branches share an ancestor. Leave the lists unchanged.
    Example: merge_kind('B', 'A', ['B', 'A'], ['A']) returns 'up-to-date'.
    Example: merge_kind('B', 'C', ['B', 'A'], ['C', 'A']) returns 'three-way'.
    """
    if incoming in from_current:
        return "up-to-date"
    if current in from_incoming:
        return "fast-forward"
    return "three-way"


def record_merge(parents, tips, current, incoming, new_id):
    """
    Return a pair (new_parents, new_tips) for an already resolved three-way merge.
    parents maps IDs to parent lists. tips maps branch names to commit IDs.
    The two named branch tips exist and differ. new_id is not yet a key in parents.
    Add new_id with the old current tip first and the incoming tip second.
    Move current to new_id. Preserve all other entries and leave both inputs unchanged.
    Example: record_merge({'B': [], 'C': []}, {'main': 'B', 'fix': 'C'},
    'main', 'fix', 'M') returns ({'B': [], 'C': [], 'M': ['B', 'C']},
    {'main': 'M', 'fix': 'C'}).
    A pair in parentheses is a tuple. Use return (a, b) to return it.
    """
    new_parents = parents.copy()
    new_tips = tips.copy()
    new_parents[new_id] = [tips[current], tips[incoming]]
    new_tips[current] = new_id
    return (new_parents, new_tips)
