def pack_snowflake(timestamp_ms, datacenter_id, machine_id, sequence, epoch_ms=1704067200000):
    delta = timestamp_ms - epoch_ms
    if not (0 <= delta < (1 << 41)):
        raise ValueError("timestamp delta out of 41-bit range")
    if not (0 <= datacenter_id < 32):
        raise ValueError("datacenter_id must be in 0..31")
    if not (0 <= machine_id < 32):
        raise ValueError("machine_id must be in 0..31")
    if not (0 <= sequence < 4096):
        raise ValueError("sequence must be in 0..4095")
    return (delta << 22) | (datacenter_id << 17) | (machine_id << 12) | sequence


def unpack_snowflake(snowflake_id, epoch_ms=1704067200000):
    if type(snowflake_id) is not int or snowflake_id < 0:
        raise ValueError("snowflake_id must be a non-negative int")
    delta = snowflake_id >> 22
    datacenter_id = (snowflake_id >> 17) & 0x1F
    machine_id = (snowflake_id >> 12) & 0x1F
    sequence = snowflake_id & 0xFFF
    return {
        "timestamp_ms": delta + epoch_ms,
        "datacenter_id": datacenter_id,
        "machine_id": machine_id,
        "sequence": sequence,
    }


def next_snowflake(state, now_ms, datacenter_id, machine_id, epoch_ms=1704067200000):
    if now_ms < state["last_ms"]:
        raise ValueError("Clock moved backwards")
    if now_ms == state["last_ms"]:
        seq = state["sequence"] + 1
        if seq >= 4096:
            raise ValueError("Sequence overflow")
    else:
        seq = 0
    delta = now_ms - epoch_ms
    if not (0 <= delta < (1 << 41)) or not (0 <= datacenter_id < 32) or not (0 <= machine_id < 32):
        raise ValueError("Snowflake field out of range")
    sf_id = (delta << 22) | (datacenter_id << 17) | (machine_id << 12) | seq
    state["last_ms"] = now_ms
    state["sequence"] = seq
    return sf_id
