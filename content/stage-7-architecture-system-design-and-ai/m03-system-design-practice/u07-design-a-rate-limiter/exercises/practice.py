def token_bucket_allow(state, now, capacity, refill_rate, cost=1):
    raise NotImplementedError


def sliding_window_log_allow(timestamps, now, window_sec, limit):
    raise NotImplementedError


def rate_limit_headers(limit, remaining, reset_epoch):
    raise NotImplementedError
