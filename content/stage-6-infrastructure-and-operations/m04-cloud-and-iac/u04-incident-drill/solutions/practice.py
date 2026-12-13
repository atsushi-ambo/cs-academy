def diagnose_pod(pod_status):
    reason = pod_status["waiting_reason"]
    if reason in ("ImagePullBackOff", "ErrImagePull"):
        return "bad_image"
    if reason == "CreateContainerConfigError":
        return "missing_config"
    if pod_status["oom_killed"]:
        return "oom_killed"
    if not pod_status["ready"]:
        return "probe_failing"
    return "healthy"


def choose_mitigation(root_cause, previous_revision_healthy):
    if root_cause == "healthy":
        return "monitor"
    if previous_revision_healthy:
        return "rollback"
    if root_cause == "oom_killed":
        return "increase_memory_limit"
    return "fix_config_and_redeploy"


def summarize_incident(events):
    first_alert = None
    last_resolved = None
    alert_count = 0
    for minute, kind, _ in events:
        if kind == "alert":
            alert_count += 1
            if first_alert is None:
                first_alert = minute
        elif kind == "resolved":
            last_resolved = minute
    duration = None if first_alert is None or last_resolved is None else last_resolved - first_alert
    return {
        "duration_min": duration,
        "alert_count": alert_count,
        "mitigated": last_resolved is not None,
    }
