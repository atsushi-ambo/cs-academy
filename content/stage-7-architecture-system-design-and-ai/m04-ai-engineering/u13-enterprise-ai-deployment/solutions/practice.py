def authorize_request(user, resource_tenant, action, role_permissions):
    if user.get("tenant") != resource_tenant:
        return (False, "tenant_mismatch")
    role = user.get("role")
    if role not in role_permissions:
        return (False, "unknown_role")
    if action not in role_permissions[role]:
        return (False, "forbidden_action")
    return (True, "allowed")


def verify_audit_chain(log):
    import hashlib
    import json

    expected_prev = "GENESIS"
    for record in log:
        if record.get("prev_hash") != expected_prev:
            return False
        payload = json.dumps(record["entry"], sort_keys=True, separators=(",", ":"))
        expected_hash = hashlib.sha256((expected_prev + payload).encode("utf-8")).hexdigest()
        if record.get("hash") != expected_hash:
            return False
        expected_prev = expected_hash
    return True


def evaluate_slo(latencies_ms, errors, total_requests, slo_target=0.99, p95_limit_ms=1000):
    import math

    if (
        not latencies_ms
        or total_requests <= 0
        or errors < 0
        or errors > total_requests
        or not (0.0 < slo_target <= 1.0)
    ):
        raise ValueError("invalid slo inputs")
    availability = (total_requests - errors) / total_requests
    ordered = sorted(latencies_ms)
    p95_ms = ordered[math.ceil(0.95 * len(ordered)) - 1]
    error_budget_remaining = max(0.0, availability - slo_target)
    within_slo = (availability >= slo_target) and (p95_ms <= p95_limit_ms)
    return {
        "availability": availability,
        "p95_ms": p95_ms,
        "error_budget_remaining": error_budget_remaining,
        "within_slo": within_slo,
    }
