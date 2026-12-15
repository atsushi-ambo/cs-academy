def percentile_latency(samples, p):
    import math
    ordered = sorted(samples)
    idx = math.ceil((p / 100) * len(ordered)) - 1
    return ordered[idx]


def missing_use_case_fields(use_case):
    missing = []
    for key in ("actor", "goal"):
        val = use_case.get(key)
        if not isinstance(val, str) or not val.strip():
            missing.append(key)
    for key in ("main_flow", "alt_flows"):
        val = use_case.get(key)
        if not isinstance(val, list) or len(val) == 0:
            missing.append(key)
    return sorted(missing)


def failed_nfrs(measured, targets):
    failed = []
    if measured["p95_ms"] > targets["p95_ms"]:
        failed.append("p95_ms")
    if measured["availability"] < targets["availability"]:
        failed.append("availability")
    if measured["rps"] < targets["rps"]:
        failed.append("rps")
    return sorted(failed)
