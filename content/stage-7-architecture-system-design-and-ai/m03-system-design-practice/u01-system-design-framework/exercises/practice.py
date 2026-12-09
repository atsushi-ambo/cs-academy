def estimate_qps(dau, requests_per_user, peak_factor=2.0):
    raise NotImplementedError


def estimate_storage_gb(daily_writes, bytes_per_item, years):
    raise NotImplementedError


def find_bottlenecks(metrics, limits):
    raise NotImplementedError
