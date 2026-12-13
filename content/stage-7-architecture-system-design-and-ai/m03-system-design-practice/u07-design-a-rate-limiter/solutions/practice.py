def token_bucket_allow(state, now, capacity, refill_rate, cost=1):
    if capacity <= 0 or refill_rate < 0 or cost <= 0:
        raise ValueError("Invalid token bucket parameters")
    elapsed = max(0.0, now - state["last_refill"])
    tokens = min(float(capacity), state["tokens"] + elapsed * refill_rate)
    state["last_refill"] = now
    if tokens >= cost:
        state["tokens"] = tokens - cost
        return True
    state["tokens"] = tokens
    return False


def sliding_window_log_allow(timestamps, now, window_sec, limit):
    if window_sec <= 0 or limit < 0:
        raise ValueError("Invalid sliding window parameters")
    cutoff = now - window_sec
    timestamps[:] = [t for t in timestamps if t > cutoff]
    if len(timestamps) < limit:
        timestamps.append(now)
        return True
    return False


def rate_limit_headers(limit, remaining, reset_epoch):
    if limit < 0 or reset_epoch < 0:
        raise ValueError("limit and reset_epoch must be non-negative")
    clamped = max(0, remaining)
    return {
        "X-RateLimit-Limit": str(limit),
        "X-RateLimit-Remaining": str(clamped),
        "X-RateLimit-Reset": str(reset_epoch),
    }
