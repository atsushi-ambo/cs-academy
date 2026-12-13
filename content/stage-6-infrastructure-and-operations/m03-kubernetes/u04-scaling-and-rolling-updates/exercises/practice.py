def max_pods_during_rollout(desired, max_surge):
    raise NotImplementedError


def min_available_pods(desired, max_unavailable):
    raise NotImplementedError


def next_rollout_action(desired, old_pods, new_pods, new_ready, max_surge, max_unavailable):
    raise NotImplementedError
