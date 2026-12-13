def percentile(values, p):
    import math

    ordered = sorted(values)
    idx = math.ceil(p / 100 * len(ordered)) - 1
    return ordered[idx]


def error_budget_remaining(total_requests, bad_requests, slo_target):
    allowed_bad = total_requests * (1 - slo_target)
    return round(allowed_bad - bad_requests, 6)


def evaluate_alert(samples, threshold, required_consecutive):
    streak = 0
    for sample in reversed(samples):
        if sample >= threshold:
            streak += 1
        else:
            break
    if streak >= required_consecutive:
        return "firing"
    if streak > 0:
        return "pending"
    return "ok"
