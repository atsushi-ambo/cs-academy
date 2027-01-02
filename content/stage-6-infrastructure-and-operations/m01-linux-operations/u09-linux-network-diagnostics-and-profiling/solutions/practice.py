def detect_nic_drops(before_stats, after_stats):
    """Detect positive NIC drop and error counter deltas between two snapshots."""
    positive = {}
    for key in set(before_stats) | set(after_stats):
        if key.endswith("dropped") or key.endswith("errors"):
            delta = after_stats.get(key, 0) - before_stats.get(key, 0)
            if delta < 0:
                raise ValueError(f"Counter decreased for {key}: {delta}")
            if delta > 0:
                positive[key] = delta
    return {"has_drops": bool(positive), "deltas": dict(sorted(positive.items()))}


def summarize_socket_states(sockets):
    """Summarize Linux socket states and count congested queues."""
    counts = {}
    congested = 0
    for sock in sockets:
        state = sock["state"]
        counts[state] = counts.get(state, 0) + 1
        if sock["recv_q"] > 0 or sock["send_q"] > 0:
            congested += 1
    return {"counts": dict(sorted(counts.items())), "congested": congested}


def find_hot_frames(stack_samples, top_k):
    """Identify the top_k hottest leaf (on-CPU) frames in folded stack samples."""
    if top_k < 1:
        raise ValueError("top_k must be at least 1")
    counts = {}
    total = 0
    for sample in stack_samples:
        frames = [part.strip() for part in sample.split(";") if part.strip()]
        if not frames:
            continue
        leaf = frames[-1]
        counts[leaf] = counts.get(leaf, 0) + 1
        total += 1
    if total == 0:
        return []
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [(frame, round(100.0 * count / total, 1)) for frame, count in ranked[:top_k]]
