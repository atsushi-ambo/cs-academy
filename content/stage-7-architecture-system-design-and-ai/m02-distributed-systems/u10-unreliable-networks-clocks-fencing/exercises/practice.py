def is_lease_valid(now_mono, lease_expiry_mono, safety_margin):
    raise NotImplementedError


def apply_fenced_write(state, key, value, token):
    raise NotImplementedError


def hlc_receive(local_pt, local_l, local_c, remote_l, remote_c):
    raise NotImplementedError
