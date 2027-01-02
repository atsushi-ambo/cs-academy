def detect_nic_drops(before_stats, after_stats):
    """Detect positive NIC drop and error counter deltas between two snapshots.

    before_stats and after_stats map counter name -> int. For every key in the
    union of both dicts ending in 'dropped' or 'errors', compute
    delta = after_stats.get(key, 0) - before_stats.get(key, 0).

    Raise ValueError if any such counter decreased (delta < 0).

    Returns:
        dict: {'has_drops': bool, 'deltas': dict(sorted positive deltas)}.
    """
    raise NotImplementedError("Implement detect_nic_drops")


def summarize_socket_states(sockets):
    """Summarize Linux socket states and count congested queues.

    sockets is a list of dicts with keys 'state' (str), 'recv_q' (int),
    and 'send_q' (int). A socket is congested when recv_q > 0 or send_q > 0.

    Returns:
        dict: {'counts': dict(sorted state -> count), 'congested': int}.
    """
    raise NotImplementedError("Implement summarize_socket_states")


def find_hot_frames(stack_samples, top_k):
    """Identify the top_k hottest leaf (on-CPU) frames in folded stack samples.

    Each sample is a semicolon-separated call stack such as 'main;parse;decode'.
    Ignore blank/whitespace-only frames and empty samples. Count the rightmost
    non-empty frame of each valid sample and return up to top_k tuples of
    (frame, round(100.0 * count / total, 1)) sorted by count desc then frame asc.

    Raise ValueError if top_k < 1. Return [] when there are no valid samples.
    """
    raise NotImplementedError("Implement find_hot_frames")
