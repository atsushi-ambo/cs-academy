def locate(address, line_bytes, slot_count):
    line = address // line_bytes
    return line, line % slot_count


def trace(addresses, line_bytes, slot_count):
    slots = [None] * slot_count
    marks = []
    for address in addresses:
        line = address // line_bytes
        slot = line % slot_count
        if slots[slot] == line:
            marks.append("H")
        else:
            marks.append("M")
            slots[slot] = line
    return "".join(marks)


def compare_traces(traces, line_bytes, slot_count):
    counts = []
    for addresses in traces:
        slots = [None] * slot_count
        misses = 0
        for address in addresses:
            line = address // line_bytes
            slot = line % slot_count
            if slots[slot] != line:
                misses += 1
                slots[slot] = line
        counts.append(misses)
    return counts
