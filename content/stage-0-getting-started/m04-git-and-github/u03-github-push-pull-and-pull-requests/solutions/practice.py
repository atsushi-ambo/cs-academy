def fetch_branches(tracking, server):
    """
    Return a new map with all branch tips advertised in server.
    Both inputs map short branch names such as 'main' to commit IDs.
    Replace any known tip for a name in server. Keep older names not in server.
    Keep both inputs unchanged. This models fetch without pruning old names.
    Example: fetch_branches({'main': 'A', 'old': 'Q'}, {'main': 'B'})
    returns {'main': 'B', 'old': 'Q'}.
    """
    updated = tracking.copy()
    for name in server:
        updated[name] = server[name]
    return updated


def push_tip(server, new_tip, from_local):
    """
    Return (accepted, remote_tip_after_push). server is the actual remote tip
    or None when the branch does not yet exist. from_local is a list of all
    commits reachable from new_tip, including new_tip. IDs are strings.
    Accept a new branch or a push that includes the current remote tip.
    Ignore server access rules in this model. Leave from_local unchanged.
    Example: push_tip('A', 'B', ['B', 'A']) returns (True, 'B').
    Example: push_tip('C', 'B', ['B', 'A']) returns (False, 'C').
    """
    if server is None or server in from_local:
        return (True, new_tip)
    return (False, server)


def pull_ff_only(local, fetched, from_local, from_fetched):
    """
    Model the step after fetch. Return (status, local_tip_after_pull).
    The two reachable lists include their own tips. All IDs are strings.
    If local already includes fetched, return ('current', local).
    If fetched includes local, return ('advanced', fetched).
    Otherwise return ('diverged', local). Keep the input lists unchanged.
    Example: pull_ff_only('A', 'B', ['A'], ['B', 'A']) returns ('advanced', 'B').
    Example: pull_ff_only('B', 'C', ['B', 'A'], ['C', 'A']) returns ('diverged', 'B').
    """
    if fetched in from_local:
        return ("current", local)
    if local in from_fetched:
        return ("advanced", fetched)
    return ("diverged", local)
