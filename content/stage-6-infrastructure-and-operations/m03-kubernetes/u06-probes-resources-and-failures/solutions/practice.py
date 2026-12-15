def probe_action(kind, consecutive_failures, threshold):
    if consecutive_failures < threshold:
        return "healthy"
    if kind == "readiness":
        return "remove_from_service"
    return "restart_container"


def can_schedule_pod(node_free, pod_requests):
    return (
        node_free["cpu_m"] >= pod_requests["cpu_m"]
        and node_free["mem_mi"] >= pod_requests["mem_mi"]
    )


def classify_container_status(exit_code, restart_count, oom_killed):
    if exit_code is None:
        return "running"
    if exit_code == 0:
        return "completed"
    if oom_killed or exit_code == 137:
        return "oom_killed"
    if restart_count >= 3:
        return "crash_loop"
    return "error"
