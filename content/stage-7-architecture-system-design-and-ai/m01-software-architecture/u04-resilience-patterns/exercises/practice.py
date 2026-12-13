def evaluate_circuit_breaker(events, failure_threshold, cooldown_seconds):
    raise NotImplementedError


def bulkhead_dispatch(requests, pool_limits):
    raise NotImplementedError


def jittered_retry_schedule(base_delay, max_delay, max_attempts, rand_units):
    raise NotImplementedError
