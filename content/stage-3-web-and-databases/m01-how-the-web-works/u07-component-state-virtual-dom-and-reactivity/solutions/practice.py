def diff_vdom(old_node, new_node):
    """Compute a minimal patch dict describing the transition from old_node to new_node."""
    if old_node is None and new_node is None:
        return {"type": "NONE"}
    if old_node is None:
        return {"type": "CREATE", "node": new_node}
    if new_node is None:
        return {"type": "REMOVE"}
    if old_node.get("tag") != new_node.get("tag"):
        return {"type": "REPLACE", "node": new_node}

    old_props = old_node.get("props") or {}
    new_props = new_node.get("props") or {}
    props_diff = {}
    for key, value in new_props.items():
        if key not in old_props or old_props[key] != value:
            props_diff[key] = value
    for key in old_props:
        if key not in new_props:
            props_diff[key] = None

    text_changed = old_node.get("text", "") != new_node.get("text", "")
    if not props_diff and not text_changed:
        return {"type": "NONE"}
    return {"type": "UPDATE", "props": props_diff, "text_changed": text_changed}


def reconcile_keyed_list(old_keys, new_keys):
    """Reconcile old_keys and new_keys into added, removed, and reused key lists."""
    old_set = set(old_keys)
    new_set = set(new_keys)
    added = [key for key in new_keys if key not in old_set]
    removed = [key for key in old_keys if key not in new_set]
    reused = [key for key in new_keys if key in old_set]
    return {"added": added, "removed": removed, "reused": reused}


def compute_reactive_order(dependents, changed):
    """Return a deterministic topological update order via Kahn's algorithm with heapq."""
    import heapq
    from collections import deque

    reachable = set()
    queue = deque()
    for node in changed:
        if node not in reachable:
            reachable.add(node)
            queue.append(node)

    graph = {}
    while queue:
        u = queue.popleft()
        downstream = set(dependents.get(u, ()))
        graph[u] = downstream
        for v in downstream:
            if v not in reachable:
                reachable.add(v)
                queue.append(v)

    indegree = {node: 0 for node in reachable}
    for u in reachable:
        for v in graph[u]:
            indegree[v] += 1

    heap = [node for node in reachable if indegree[node] == 0]
    heapq.heapify(heap)
    order = []
    while heap:
        u = heapq.heappop(heap)
        order.append(u)
        for v in graph[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                heapq.heappush(heap, v)

    if len(order) != len(reachable):
        raise ValueError("Cycle detected in reactive dependency graph")

    return order
