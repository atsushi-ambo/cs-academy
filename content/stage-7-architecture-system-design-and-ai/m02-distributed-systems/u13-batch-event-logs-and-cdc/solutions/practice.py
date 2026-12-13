def map_reduce_word_count(chunks):
    mapped = [(word.lower(), 1) for chunk in chunks for word in chunk.split()]
    grouped = {}
    for key, val in mapped:
        grouped.setdefault(key, []).append(val)
    return {key: sum(vals) for key, vals in grouped.items()}


def append_partitioned_log(partitions, key, payload):
    new_partitions = [list(part) for part in partitions]
    pid = sum(ord(c) for c in key) % len(new_partitions)
    offset = len(new_partitions[pid])
    new_partitions[pid].append((offset, key, payload))
    return pid, offset, new_partitions


def apply_cdc_events(state, events):
    new_state = dict(state)
    for event in events:
        op = event["op"]
        key = event["key"]
        if op in ("c", "u"):
            new_state[key] = event["after"]
        elif op == "d":
            new_state.pop(key, None)
    return new_state
