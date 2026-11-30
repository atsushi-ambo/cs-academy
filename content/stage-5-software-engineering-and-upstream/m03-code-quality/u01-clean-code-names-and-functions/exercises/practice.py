def needs_retry(failed, attempts, cap):
    raise NotImplementedError


def retry_label(can_retry):
    raise NotImplementedError


def retry_report(jobs, cap, decide, label):
    raise NotImplementedError
