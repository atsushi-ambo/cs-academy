def enqueue_once(queue, seen, job_id, address):
    raise NotImplementedError


def cron_matches(schedule, hour, minute):
    raise NotImplementedError


def work_once(queue, send):
    raise NotImplementedError
