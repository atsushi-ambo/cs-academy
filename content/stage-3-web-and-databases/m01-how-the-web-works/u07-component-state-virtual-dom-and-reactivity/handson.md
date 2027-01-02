# Terminal Lab: Virtual DOM Diffing, Keyed Lists, and Reactive Ordering

Use `python3` in your terminal to test minimal Virtual DOM patches, compare keyed list reconciliation, and watch Kahn's algorithm produce a glitch-free topological update order.

## Step 1: Run Virtual DOM diffing and keyed list reconciliation

```sh
python3 - <<'EOF'
def diff_vdom(old_node, new_node):
    if old_node is None and new_node is None:
        return {"type": "NONE"}
    if old_node is None:
        return {"type": "CREATE", "node": new_node}
    if new_node is None:
        return {"type": "REMOVE"}
    if old_node.get("tag") != new_node.get("tag"):
        return {"type": "REPLACE", "node": new_node}
    old_p = old_node.get("props") or {}
    new_p = new_node.get("props") or {}
    diff = {k: v for k, v in new_p.items() if k not in old_p or old_p[k] != v}
    for k in old_p:
        if k not in new_p:
            diff[k] = None
    text_changed = old_node.get("text", "") != new_node.get("text", "")
    if not diff and not text_changed:
        return {"type": "NONE"}
    return {"type": "UPDATE", "props": diff, "text_changed": text_changed}

def reconcile_keyed_list(old_keys, new_keys):
    old_s, new_s = set(old_keys), set(new_keys)
    return {
        "added": [k for k in new_keys if k not in old_s],
        "removed": [k for k in old_keys if k not in new_s],
        "reused": [k for k in new_keys if k in old_s],
    }

v1 = {"tag": "button", "props": {"class": "btn", "disabled": True}, "text": "Save"}
v2 = {"tag": "button", "props": {"class": "btn primary"}, "text": "Saving..."}
print("patch:", diff_vdom(v1, v2))
print("same :", diff_vdom(v1, v1))
print("keys :", reconcile_keyed_list(["a", "b", "c", "d"], ["c", "e", "a", "f"]))
EOF
```

Expected output:

```text
patch: {'type': 'UPDATE', 'props': {'class': 'btn primary', 'disabled': None}, 'text_changed': True}
same : {'type': 'NONE'}
keys : {'added': ['e', 'f'], 'removed': ['b', 'd'], 'reused': ['c', 'a']}
```

## Step 2: Schedule a glitch-free diamond reactive graph

```sh
python3 - <<'EOF'
import heapq
from collections import deque

def compute_reactive_order(dependents, changed):
    reachable = set()
    q = deque()
    for node in changed:
        if node not in reachable:
            reachable.add(node)
            q.append(node)
    graph = {}
    while q:
        u = q.popleft()
        downstream = set(dependents.get(u, ()))
        graph[u] = downstream
        for v in downstream:
            if v not in reachable:
                reachable.add(v)
                q.append(v)
    indegree = {n: 0 for n in reachable}
    for u in reachable:
        for v in graph[u]:
            indegree[v] += 1
    heap = [n for n in reachable if indegree[n] == 0]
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

deps = {
    "price": ["tax", "subtotal"],
    "subtotal": ["total"],
    "tax": ["total"],
    "total": [],
    "dead_x": ["dead_y"],
    "dead_y": ["dead_x"],
}
print("order:", compute_reactive_order(deps, ["price"]))
EOF
```

## Step 3: 壊して観察する（Break and observe）

1. In Step 1, remove the `for k in old_p:` loop and notice how `'disabled': None` vanishes from `patch`—the real DOM button would stay disabled!
2. In Step 1, change `v2["tag"]` from `"button"` to `"a"` and watch the patch switch from `UPDATE` to `REPLACE`.
3. In Step 2, change `changed` from `["price"]` to `["dead_x"]` and observe `ValueError: Cycle detected in reactive dependency graph` trigger immediately when entering the unreachable cycle.

## Checklist

- [ ] You verified `diff_vdom` outputs `UPDATE` with `None` for removed props and `NONE` when unchanged.
- [ ] You confirmed `reconcile_keyed_list` preserves `new_keys` order for `added`/`reused` and `old_keys` order for `removed`.
- [ ] You observed the diamond graph update `["price", "subtotal", "tax", "total"]` cleanly while ignoring the unreachable cycle `dead_x <-> dead_y`.
