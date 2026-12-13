def project_pert(tasks):
    import math
    total_expected = sum((o + 4 * m + p) / 6 for o, m, p in tasks)
    total_variance = sum(((p - o) / 6) ** 2 for o, m, p in tasks)
    return (round(total_expected, 2), round(math.sqrt(total_variance), 2))


def plan_sprint(backlog, capacity):
    remaining = capacity
    selected = []
    for task_id, points in backlog:
        if points <= remaining:
            selected.append(task_id)
            remaining -= points
    return selected


def needs_breakdown(tasks, max_sd):
    flagged = []
    for name, o, m, p in tasks:
        if (p - o) / 6 > max_sd:
            flagged.append(name)
    return flagged
