def max_pods_during_rollout(desired, max_surge):
    import math

    if isinstance(max_surge, str):
        pct = int(max_surge.rstrip("%"))
        surge = math.ceil(desired * pct / 100)
    else:
        surge = max_surge
    return desired + surge


def min_available_pods(desired, max_unavailable):
    import math

    if isinstance(max_unavailable, str):
        pct = int(max_unavailable.rstrip("%"))
        unavailable = math.floor(desired * pct / 100)
    else:
        unavailable = max_unavailable
    return max(0, desired - unavailable)


def next_rollout_action(desired, old_pods, new_pods, new_ready, max_surge, max_unavailable):
    import math

    if old_pods == 0 and new_ready == desired:
        return "complete"
    if isinstance(max_surge, str):
        surge = math.ceil(desired * int(max_surge.rstrip("%")) / 100)
    else:
        surge = max_surge
    if isinstance(max_unavailable, str):
        unavailable = math.floor(desired * int(max_unavailable.rstrip("%")) / 100)
    else:
        unavailable = max_unavailable
    max_total = desired + surge
    min_avail = max(0, desired - unavailable)
    if new_pods < desired and (old_pods + new_pods) < max_total:
        return "scale_up_new"
    if old_pods > 0 and (old_pods - 1 + new_ready) >= min_avail:
        return "scale_down_old"
    return "wait"
