def vc_happens_before(vc_a, vc_b):
    raise NotImplementedError


def deliver_causal(buffer, local_vc):
    raise NotImplementedError


def deliver_total_order(messages, next_seq):
    raise NotImplementedError
