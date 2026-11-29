def locate(address, line_bytes, slot_count):
    raise NotImplementedError


def trace(addresses, line_bytes, slot_count):
    slots = [None] * slot_count
    raise NotImplementedError


def compare_traces(traces, line_bytes, slot_count):
    raise NotImplementedError
