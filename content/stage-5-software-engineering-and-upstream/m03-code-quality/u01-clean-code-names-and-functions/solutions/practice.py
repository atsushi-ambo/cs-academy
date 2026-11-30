def needs_retry(failed, attempts, cap):
    return failed and attempts < cap


def retry_label(can_retry):
    return "retry" if can_retry else "stop"


def retry_report(jobs, cap, decide, label):
    rows = []
    for name, failed, attempts in jobs:
        can_retry = decide(failed, attempts, cap)
        rows.append((name, label(can_retry)))
    return rows
