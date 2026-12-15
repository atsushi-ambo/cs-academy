def resolve_overlay(layers, path):
    for layer in reversed(layers):
        if path in layer:
            return layer[path]
    return None


def check_cgroup_memory(usage_mb, limit_mb):
    if limit_mb <= 0:
        return "unbounded"
    if usage_mb > limit_mb:
        return "oom_killed"
    if usage_mb >= 0.9 * limit_mb:
        return "near_limit"
    return "ok"


def container_isolation_summary(spec):
    ns = set(spec["namespaces"])
    limit = spec.get("memory_limit_mb")
    mounts = spec.get("mounts", [])
    return {
        "pid_isolated": "pid" in ns,
        "net_isolated": "net" in ns,
        "memory_bounded": bool(limit is not None and limit > 0),
        "has_persistent_volume": any(m.get("type") == "volume" for m in mounts),
    }
