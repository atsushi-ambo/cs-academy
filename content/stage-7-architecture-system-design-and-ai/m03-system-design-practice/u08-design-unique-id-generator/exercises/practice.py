def pack_snowflake(timestamp_ms, datacenter_id, machine_id, sequence, epoch_ms=1704067200000):
    raise NotImplementedError


def unpack_snowflake(snowflake_id, epoch_ms=1704067200000):
    raise NotImplementedError


def next_snowflake(state, now_ms, datacenter_id, machine_id, epoch_ms=1704067200000):
    raise NotImplementedError
