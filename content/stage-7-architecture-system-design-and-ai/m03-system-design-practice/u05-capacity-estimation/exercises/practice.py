def estimate_qps(dau, actions_per_user, peak_multiplier=2.5):
    raise NotImplementedError


def estimate_storage_gb(daily_records, bytes_per_record, years=5, replication_factor=3):
    raise NotImplementedError


def estimate_cache_gb(daily_reads, payload_bytes, hot_ratio=0.2):
    raise NotImplementedError
