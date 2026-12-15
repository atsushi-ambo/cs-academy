def next_interval_run(last_run_ts, interval_sec, now_ts):
    if (
        type(last_run_ts) is not int
        or last_run_ts < 0
        or type(interval_sec) is not int
        or interval_sec <= 0
        or type(now_ts) is not int
        or now_ts < 0
    ):
        raise ValueError("Invalid schedule timing parameters")
    if last_run_ts + interval_sec > now_ts:
        return last_run_ts + interval_sec
    steps = (now_ts - last_run_ts) // interval_sec + 1
    return last_run_ts + steps * interval_sec


def acquire_task_lease(tasks, task_id, worker_id, now_ts, lease_sec):
    if (
        not isinstance(task_id, str)
        or not task_id
        or not isinstance(worker_id, str)
        or not worker_id
        or type(now_ts) is not int
        or now_ts < 0
        or type(lease_sec) is not int
        or lease_sec <= 0
    ):
        raise ValueError("Invalid lease parameters")
    if task_id not in tasks:
        raise ValueError(f"Unknown task_id: {task_id}")
    task = tasks[task_id]
    status = task["status"]
    can_lease = status == "pending" or (status == "running" and task["lease_until"] <= now_ts)
    if not can_lease:
        return False
    task["status"] = "running"
    task["owner"] = worker_id
    task["lease_until"] = now_ts + lease_sec
    return True


def schedule_retry_or_dlq(task, attempt, max_attempts, base_delay_sec, max_delay_sec, now_ts):
    if (
        type(attempt) is not int
        or attempt < 1
        or type(max_attempts) is not int
        or max_attempts < 1
        or type(base_delay_sec) is not int
        or base_delay_sec <= 0
        or type(max_delay_sec) is not int
        or max_delay_sec < base_delay_sec
        or type(now_ts) is not int
        or now_ts < 0
    ):
        raise ValueError("Invalid retry parameters")
    task["attempts"] = attempt
    if attempt >= max_attempts:
        task["status"] = "dlq"
        task["next_run_ts"] = None
        return {"status": "dlq", "delay_sec": None, "next_run_ts": None}
    delay = min(max_delay_sec, base_delay_sec * (2 ** (attempt - 1)))
    next_run = now_ts + delay
    task["status"] = "pending"
    task["next_run_ts"] = next_run
    return {"status": "pending", "delay_sec": delay, "next_run_ts": next_run}
