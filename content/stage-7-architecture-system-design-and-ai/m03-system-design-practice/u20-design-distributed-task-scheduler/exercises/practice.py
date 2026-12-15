def next_interval_run(last_run_ts, interval_sec, now_ts):
    raise NotImplementedError


def acquire_task_lease(tasks, task_id, worker_id, now_ts, lease_sec):
    raise NotImplementedError


def schedule_retry_or_dlq(task, attempt, max_attempts, base_delay_sec, max_delay_sec, now_ts):
    raise NotImplementedError
