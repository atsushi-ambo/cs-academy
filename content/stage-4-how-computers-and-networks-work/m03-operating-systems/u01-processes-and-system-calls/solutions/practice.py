def request(pid, call, path, file_sizes):
    if call == "getpid":
        return "ok", pid
    if call == "stat_size":
        if path in file_sizes:
            return "ok", file_sizes[path]
        return "missing", None
    return "unknown", None


def timeline(state, events):
    moves = {
        ("ready", "dispatch"): "running",
        ("running", "tick"): "ready",
        ("running", "read"): "blocked",
        ("blocked", "input"): "ready",
        ("running", "exit"): "exited",
    }
    states = []
    for event in events:
        state = moves.get((state, event), state)
        states.append(state)
    return states


def run_turns(jobs):
    queue = jobs[:]
    turns = []
    while queue:
        pid, work = queue.pop(0)
        turns.append(pid)
        if work > 1:
            queue.append((pid, work - 1))
    return turns
