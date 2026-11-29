def request(pid, call, path, file_sizes):
    raise NotImplementedError


def timeline(state, events):
    moves = {
        ("ready", "dispatch"): "running",
        ("running", "tick"): "ready",
        ("running", "read"): "blocked",
        ("blocked", "input"): "ready",
        ("running", "exit"): "exited",
    }
    raise NotImplementedError


def run_turns(jobs):
    raise NotImplementedError
