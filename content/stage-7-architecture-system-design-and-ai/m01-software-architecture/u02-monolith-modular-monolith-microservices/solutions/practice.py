def find_boundary_violations(edges, allowed_deps):
    violations = []
    for caller, target in edges:
        caller_mod, _ = caller.split(".", 1)
        target_mod, target_sym = target.split(".", 1)
        if caller_mod == target_mod:
            continue
        allowed = allowed_deps.get(caller_mod, ())
        if target_sym.startswith("_") or target_mod not in allowed:
            violations.append((caller, target))
    return violations


def fanout_latency_ms(service_times_ms, mode, overhead_ms=0):
    if mode not in ("sequential", "parallel"):
        raise ValueError("invalid mode")
    if not service_times_ms:
        return 0
    if mode == "sequential":
        return sum(t + overhead_ms for t in service_times_ms)
    return max(service_times_ms) + overhead_ms


def strangler_route(path, routes, default="monolith"):
    best_len = -1
    best_service = default
    for prefix, service in routes.items():
        clean = prefix.rstrip("/")
        if path == prefix or path.startswith(clean + "/"):
            if len(prefix) > best_len:
                best_len = len(prefix)
                best_service = service
    return best_service


def detect_cycles(graph):
    visiting = set()
    visited = set()

    def dfs(node):
        if node in visiting:
            return True
        if node in visited:
            return False
        visiting.add(node)
        for nxt in graph.get(node, ()):
            if dfs(nxt):
                return True
        visiting.remove(node)
        visited.add(node)
        return False

    return any(dfs(start) for start in graph if start not in visited)
