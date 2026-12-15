def triage_use_metrics(resources):
    alerts = []
    for name, metrics in resources.items():
        reasons = []
        if metrics.get("errors", 0) > 0:
            reasons.append("errors")
        if metrics.get("saturation", 0) > 0:
            reasons.append("saturated")
        if metrics.get("utilization", 0.0) >= 0.85:
            reasons.append("high_utilization")
        if reasons:
            alerts.append((name, tuple(reasons)))
    alerts.sort(key=lambda item: (-len(item[1]), item[0]))
    return alerts


def summarize_red_window(requests):
    import math

    if not requests:
        raise ValueError("empty requests")

    count = len(requests)
    errors = sum(1 for ok, _ in requests if not ok)
    latencies = sorted(latency for _, latency in requests)

    def nearest_rank(pct):
        idx = max(0, min(count - 1, math.ceil((pct / 100.0) * count) - 1))
        return latencies[idx]

    return {
        "count": count,
        "error_rate": round(errors / count, 4),
        "mean_ms": round(sum(latencies) / count, 2),
        "p95_ms": nearest_rank(95),
        "p99_ms": nearest_rank(99),
    }


def simulate_mm_queue_backlog(arrivals_per_tick, service_capacity):
    if service_capacity < 1:
        raise ValueError("invalid service_capacity")

    backlog = 0
    history = []
    max_backlog = 0
    for arrivals in arrivals_per_tick:
        if arrivals < 0:
            raise ValueError("negative arrivals")
        available = backlog + arrivals
        served = min(available, service_capacity)
        backlog = available - served
        if backlog > max_backlog:
            max_backlog = backlog
        history.append((backlog, served))
    return history, max_backlog
