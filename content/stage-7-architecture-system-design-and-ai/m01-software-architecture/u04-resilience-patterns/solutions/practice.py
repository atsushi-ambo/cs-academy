def evaluate_circuit_breaker(events, failure_threshold, cooldown_seconds):
    if failure_threshold < 1:
        raise ValueError("invalid failure_threshold")
    if cooldown_seconds < 0:
        raise ValueError("invalid cooldown_seconds")

    state = "closed"
    consecutive_failures = 0
    opened_at = 0
    allowed = 0
    rejected = 0

    for timestamp, ok in events:
        if state == "open" and timestamp - opened_at >= cooldown_seconds:
            state = "half_open"
        if state == "open":
            rejected += 1
            continue

        allowed += 1
        if ok:
            consecutive_failures = 0
            state = "closed"
        else:
            if state == "half_open":
                state = "open"
                opened_at = timestamp
                consecutive_failures = failure_threshold
            else:
                consecutive_failures += 1
                if consecutive_failures >= failure_threshold:
                    state = "open"
                    opened_at = timestamp

    return state, allowed, rejected


def bulkhead_dispatch(requests, pool_limits):
    active = {service: 0 for service in pool_limits}
    accepted = 0
    rejected = 0

    for action, service in requests:
        if service not in pool_limits:
            raise KeyError(service)
        if action == "acquire":
            if active[service] < pool_limits[service]:
                active[service] += 1
                accepted += 1
            else:
                rejected += 1
        elif action == "release":
            if active[service] > 0:
                active[service] -= 1
        else:
            raise ValueError(f"unknown action: {action}")

    return {"accepted": accepted, "rejected": rejected, "active": active}


def jittered_retry_schedule(base_delay, max_delay, max_attempts, rand_units):
    if base_delay <= 0 or max_delay < base_delay:
        raise ValueError("invalid delay bounds")
    if max_attempts < 1:
        raise ValueError("invalid max_attempts")
    if len(rand_units) < max_attempts:
        raise ValueError("insufficient rand_units")

    delays = []
    for attempt in range(max_attempts):
        unit = rand_units[attempt]
        if not 0.0 <= unit <= 1.0:
            raise ValueError("rand_unit out of range")
        cap = min(max_delay, base_delay * (2 ** attempt))
        delays.append(round(unit * cap, 3))
    return delays
