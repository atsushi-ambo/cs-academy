def next_phase(phases, done):
    for phase in phases:
        if phase not in done:
            return phase
    return None


def plan_iteration(backlog, budget):
    picked = []
    for task, points in backlog:
        if points > budget:
            break
        picked.append(task)
        budget -= points
    return picked


def promote_task(backlog, task):
    if task not in backlog:
        return backlog[:]
    ordered = [task]
    for name in backlog:
        if name != task:
            ordered.append(name)
    return ordered
