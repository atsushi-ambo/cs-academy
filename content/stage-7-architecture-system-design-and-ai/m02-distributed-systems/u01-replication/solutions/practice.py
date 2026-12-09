def apply_log(state, log, offset):
    new_state = dict(state)
    new_offset = offset
    for seq, key, value in log:
        if seq > new_offset:
            new_state[key] = value
            new_offset = seq
    return new_state, new_offset


def monotonic_read(key, min_offset, replicas, leader):
    chosen = leader
    for replica in replicas:
        if replica["offset"] >= min_offset:
            chosen = replica
            break
    return chosen["data"].get(key), chosen["offset"]


def elect_new_leader(followers):
    healthy = [follower for follower in followers if follower["healthy"]]
    if not healthy:
        return None
    winner = min(healthy, key=lambda follower: (-follower["offset"], follower["id"]))
    return winner["id"]
