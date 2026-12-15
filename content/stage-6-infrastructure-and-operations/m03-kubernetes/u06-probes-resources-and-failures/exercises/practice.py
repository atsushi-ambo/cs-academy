def probe_action(kind, consecutive_failures, threshold):
    raise NotImplementedError


def can_schedule_pod(node_free, pod_requests):
    raise NotImplementedError


def classify_container_status(exit_code, restart_count, oom_killed):
    raise NotImplementedError
