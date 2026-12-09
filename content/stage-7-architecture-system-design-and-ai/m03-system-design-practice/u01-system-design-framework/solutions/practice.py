def estimate_qps(dau, requests_per_user, peak_factor=2.0):
    if dau < 0 or requests_per_user < 0 or peak_factor < 1:
        raise ValueError("invalid capacity inputs")
    avg_qps = (dau * requests_per_user) / 86_400
    peak_qps = avg_qps * peak_factor
    return {"avg_qps": round(avg_qps, 2), "peak_qps": round(peak_qps, 2)}


def estimate_storage_gb(daily_writes, bytes_per_item, years):
    if daily_writes < 0 or bytes_per_item < 0 or years < 0:
        raise ValueError("invalid storage inputs")
    total_bytes = daily_writes * bytes_per_item * 365 * years
    return round(total_bytes / 1_000_000_000, 2)


def find_bottlenecks(metrics, limits):
    return sorted(
        name for name in metrics
        if name in limits and metrics[name] > limits[name]
    )
