def is_lease_valid(now_mono, lease_expiry_mono, safety_margin):
    return now_mono + safety_margin < lease_expiry_mono


def apply_fenced_write(state, key, value, token):
    new_state = {"data": dict(state["data"]), "max_token": state["max_token"]}
    if token <= new_state["max_token"]:
        return False, new_state
    new_state["data"][key] = value
    new_state["max_token"] = token
    return True, new_state


def hlc_receive(local_pt, local_l, local_c, remote_l, remote_c):
    new_l = max(local_pt, local_l, remote_l)
    if new_l == local_l and new_l == remote_l:
        new_c = max(local_c, remote_c) + 1
    elif new_l == local_l:
        new_c = local_c + 1
    elif new_l == remote_l:
        new_c = remote_c + 1
    else:
        new_c = 0
    return new_l, new_c
