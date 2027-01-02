def plan_canary_rollout(hosts, batch_sizes, failed_hosts):
    """Plan and simulate a wave-by-wave canary rollout across hosts."""
    if not batch_sizes or any(size <= 0 for size in batch_sizes):
        raise ValueError("batch_sizes must be non-empty with positive integers")

    failed_set = set(failed_hosts)
    succeeded = []
    failed = []
    skipped = []
    halted = False
    index = 0
    wave_number = 0

    while index < len(hosts):
        size = batch_sizes[wave_number] if wave_number < len(batch_sizes) else batch_sizes[-1]
        wave = hosts[index:index + size]
        index += size
        wave_number += 1

        if halted:
            skipped.extend(wave)
            continue

        wave_failed = []
        for host in wave:
            if host in failed_set:
                wave_failed.append(host)
            else:
                succeeded.append(host)

        if wave_failed:
            failed.extend(wave_failed)
            halted = True

    return {
        "succeeded": succeeded,
        "failed": failed,
        "skipped": skipped,
        "halted": halted,
    }


def check_idempotent_convergence(current_state, desired_state):
    """Compare current_state against desired_state without mutating either dict."""
    changes = []
    for key in sorted(desired_state):
        desired_value = desired_state[key]
        if key not in current_state or current_state[key] != desired_value:
            changes.append({
                "key": key,
                "from": current_state.get(key),
                "to": desired_value,
            })

    next_state = dict(current_state)
    next_state.update(desired_state)

    return {
        "changed": bool(changes),
        "changes": changes,
        "next_state": next_state,
    }


def gang_schedule_jobs(available_gpus, jobs):
    """Schedule multi-GPU jobs using priority-ordered skip-to-fit gang scheduling."""
    ordered = sorted(jobs, key=lambda job: (-job["priority"], job["id"]))
    remaining = available_gpus
    scheduled = []
    queued = []

    for job in ordered:
        needed = job["gpus"]
        if needed <= remaining:
            remaining -= needed
            scheduled.append(job["id"])
        else:
            queued.append(job["id"])

    return {
        "scheduled": scheduled,
        "queued": queued,
        "free_gpus": remaining,
    }
