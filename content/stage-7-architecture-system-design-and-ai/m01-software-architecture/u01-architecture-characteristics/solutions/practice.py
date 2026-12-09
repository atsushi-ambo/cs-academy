def series_availability(rates):
    if not rates:
        raise ValueError("empty rates")
    total = 1.0
    for rate in rates:
        if rate < 0.0 or rate > 1.0:
            raise ValueError("invalid rate")
        total *= rate
    return float(total)


def percentile_latency(samples_ms, pct):
    import math

    if not samples_ms:
        raise ValueError("empty samples")
    if pct <= 0 or pct > 100:
        raise ValueError("invalid percentile")
    ordered = sorted(samples_ms)
    index = math.ceil((pct / 100) * len(ordered)) - 1
    return ordered[index]


def error_budget_minutes(sla_percent, window_minutes):
    if sla_percent < 0 or sla_percent > 100:
        raise ValueError("invalid sla")
    if window_minutes < 0:
        raise ValueError("invalid window")
    return float(window_minutes * (1 - sla_percent / 100))


def simulate_circuit_breaker(events, failure_threshold):
    if failure_threshold < 1:
        raise ValueError("invalid threshold")
    executed = 0
    failed = 0
    short_circuited = 0
    streak = 0
    state = "closed"
    for event in events:
        if state == "open":
            short_circuited += 1
            continue
        executed += 1
        if event == "fail":
            failed += 1
            streak += 1
            if streak >= failure_threshold:
                state = "open"
        else:
            streak = 0
    return {
        "executed": executed,
        "failed": failed,
        "short_circuited": short_circuited,
        "state": state,
    }
