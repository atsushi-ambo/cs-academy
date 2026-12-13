def vc_happens_before(vc_a, vc_b):
    keys = set(vc_a) | set(vc_b)
    return all(vc_a.get(k, 0) <= vc_b.get(k, 0) for k in keys) and any(
        vc_a.get(k, 0) < vc_b.get(k, 0) for k in keys
    )


def deliver_causal(buffer, local_vc):
    vc = dict(local_vc)
    pending = list(buffer)
    delivered = []
    while True:
        progressed = False
        for msg in list(pending):
            sender = msg["sender"]
            mvc = msg["vc"]
            if mvc.get(sender, 0) == vc.get(sender, 0) + 1 and all(
                mvc.get(k, 0) <= vc.get(k, 0) for k in mvc if k != sender
            ):
                delivered.append(msg["id"])
                vc[sender] = vc.get(sender, 0) + 1
                pending.remove(msg)
                progressed = True
        if not progressed:
            break
    return delivered, vc


def deliver_total_order(messages, next_seq):
    pending = {}
    for seq, payload in messages:
        if seq >= next_seq:
            pending.setdefault(seq, payload)
    delivered = []
    while next_seq in pending:
        delivered.append(pending.pop(next_seq))
        next_seq += 1
    return delivered, next_seq
