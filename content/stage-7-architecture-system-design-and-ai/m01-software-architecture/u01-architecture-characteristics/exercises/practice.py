def series_availability(rates):
    raise NotImplementedError


def percentile_latency(samples_ms, pct):
    raise NotImplementedError


def error_budget_minutes(sla_percent, window_minutes):
    raise NotImplementedError


def simulate_circuit_breaker(events, failure_threshold):
    raise NotImplementedError
