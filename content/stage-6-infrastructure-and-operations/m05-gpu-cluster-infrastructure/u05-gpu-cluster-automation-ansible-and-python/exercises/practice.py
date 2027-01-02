def plan_canary_rollout(hosts, batch_sizes, failed_hosts):
    """Plan and simulate a wave-by-wave canary rollout across hosts.

    Split ``hosts`` into waves according to ``batch_sizes``. If there are more
    hosts than entries in ``batch_sizes``, repeat the last batch size for all
    remaining waves. Raise ``ValueError`` if ``batch_sizes`` is empty or if any
    size is less than or equal to 0.

    Execute one wave at a time. For each wave, hosts present in
    ``failed_hosts`` are recorded in ``failed`` and all other hosts in that
    wave are recorded in ``succeeded``. If any host in the wave fails, set
    ``halted`` to ``True`` immediately and place all hosts from later waves
    into ``skipped`` without executing them.

    Return:
        {"succeeded": [...], "failed": [...], "skipped": [...], "halted": bool}
    """
    raise NotImplementedError("Implement plan_canary_rollout")


def check_idempotent_convergence(current_state, desired_state):
    """Compare current_state against desired_state without mutating either dict.

    For each key in ``desired_state`` in sorted key order, record a change dict
    ``{"key": k, "from": current_state.get(k), "to": v}`` whenever ``k`` is
    missing from ``current_state`` or ``current_state[k] != v``.

    Build a new merged dict ``next_state`` that preserves keys only present in
    ``current_state`` and applies every key/value from ``desired_state``.

    Return:
        {"changed": bool(changes), "changes": changes, "next_state": next_state}
    """
    raise NotImplementedError("Implement check_idempotent_convergence")


def gang_schedule_jobs(available_gpus, jobs):
    """Schedule multi-GPU jobs using priority-ordered skip-to-fit gang scheduling.

    Each item in ``jobs`` is a dict ``{"id": str, "priority": int, "gpus": int}``.
    Sort jobs by ``priority`` descending, breaking ties by ``id`` ascending.

    Iterate in that sorted order. If ``job["gpus"] <= remaining``, allocate
    all GPUs for that job, subtract ``job["gpus"]`` from ``remaining``, and
    append ``job["id"]`` to ``scheduled``. Otherwise leave ``remaining``
    unchanged and append ``job["id"]`` to ``queued``.

    Return:
        {"scheduled": [...], "queued": [...], "free_gpus": remaining}
    """
    raise NotImplementedError("Implement gang_schedule_jobs")
