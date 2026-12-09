def apply_log(state, log, offset):
    raise NotImplementedError


def monotonic_read(key, min_offset, replicas, leader):
    raise NotImplementedError


def elect_new_leader(followers):
    raise NotImplementedError
