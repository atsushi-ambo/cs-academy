def downsample_avg(points, bucket_sec):
    if type(bucket_sec) is not int or bucket_sec <= 0:
        raise ValueError("bucket_sec must be a positive int")
    buckets = {}
    for ts, value in points:
        b_ts = (ts // bucket_sec) * bucket_sec
        buckets.setdefault(b_ts, []).append(value)
    return [
        (b_ts, round(sum(vals) / len(vals), 2))
        for b_ts, vals in sorted(buckets.items())
    ]


def evaluate_threshold_alert(points, threshold, min_consecutive):
    if type(min_consecutive) is not int or min_consecutive < 1:
        raise ValueError("min_consecutive must be an int >= 1")
    streak = 0
    for _, value in sorted(points, key=lambda p: p[0]):
        if value > threshold:
            streak += 1
            if streak >= min_consecutive:
                return True
        else:
            streak = 0
    return False


def group_alerts(alerts, group_by_keys):
    groups = {}
    for alert in alerts:
        labels = alert.get("labels", {})
        key = tuple(labels.get(k, "") for k in group_by_keys)
        groups.setdefault(key, []).append(alert["name"])
    return groups
