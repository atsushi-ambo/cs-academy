def quorum_read(responses):
    if not responses:
        raise ValueError("no responses")
    _, value = max(responses, key=lambda item: item[0])
    return value


def lamport_receive(local_clock, received_clock):
    return max(local_clock, received_clock) + 1


def election_winner(votes, total_nodes):
    needed = total_nodes // 2 + 1
    counts = {}
    for candidate in votes:
        counts[candidate] = counts.get(candidate, 0) + 1
        if counts[candidate] >= needed:
            return candidate
    return None
