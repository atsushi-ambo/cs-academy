def diff_vdom(old_node, new_node):
    """Compute a minimal patch dict describing the transition from old_node to new_node.

    Each node is either None or a dict {"tag": str, "props": dict, "text": str}.
    Rules:
    - Both None -> {"type": "NONE"}
    - old_node is None -> {"type": "CREATE", "node": new_node}
    - new_node is None -> {"type": "REMOVE"}
    - Different tag -> {"type": "REPLACE", "node": new_node}
    - Same tag -> compare props (changed/added keys map to new value; removed keys map to None)
      and text_changed = (old_node.get("text", "") != new_node.get("text", "")).
      If props diff is empty and not text_changed, return {"type": "NONE"}.
      Otherwise return {"type": "UPDATE", "props": props_diff, "text_changed": text_changed}.
    """
    raise NotImplementedError("Implement diff_vdom")


def reconcile_keyed_list(old_keys, new_keys):
    """Reconcile old_keys and new_keys into added, removed, and reused key lists.

    Return {"added": [...], "removed": [...], "reused": [...]}.
    Preserve new_keys order for "added" and "reused", and old_keys order for "removed".
    """
    raise NotImplementedError("Implement reconcile_keyed_list")


def compute_reactive_order(dependents, changed):
    """Return a deterministic topological update order for all nodes reachable from changed.

    dependents maps each node -> iterable of downstream computed nodes.
    changed is an iterable of dirty root signal names.
    Use Kahn's algorithm with heapq so ties break lexicographically.
    Raise ValueError if a cycle exists within the reachable affected subgraph.
    """
    raise NotImplementedError("Implement compute_reactive_order")
