def estimate_qps(dau, actions_per_user, peak_multiplier=2.5):
    if dau < 0 or actions_per_user < 0 or peak_multiplier < 1:
        raise ValueError("Invalid QPS parameters")
    avg_qps = (dau * actions_per_user) / 86400
    peak_qps = avg_qps * peak_multiplier
    return {"avg_qps": round(avg_qps, 2), "peak_qps": round(peak_qps, 2)}


def estimate_storage_gb(daily_records, bytes_per_record, years=5, replication_factor=3):
    if daily_records < 0 or bytes_per_record < 0 or years <= 0 or replication_factor < 1:
        raise ValueError("Invalid storage parameters")
    total_bytes = daily_records * bytes_per_record * 365 * years * replication_factor
    return round(total_bytes / 1_000_000_000, 2)


def estimate_cache_gb(daily_reads, payload_bytes, hot_ratio=0.2):
    if daily_reads < 0 or payload_bytes < 0 or not (0 < hot_ratio <= 1):
        raise ValueError("Invalid cache parameters")
    hot_bytes = daily_reads * payload_bytes * hot_ratio
    return round(hot_bytes / 1_000_000_000, 2)
