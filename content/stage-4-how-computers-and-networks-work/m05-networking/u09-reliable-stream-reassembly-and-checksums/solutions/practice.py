def internet_checksum(data):
    """Compute the RFC 1071 16-bit one's complement Internet checksum."""
    if isinstance(data, (bytes, bytearray)):
        raw = bytes(data)
    else:
        items = list(data)
        for value in items:
            if not (0 <= value <= 255):
                raise ValueError(f"byte value out of range: {value}")
        raw = bytes(items)

    if len(raw) % 2 == 1:
        raw += b"\x00"

    total = 0
    for i in range(0, len(raw), 2):
        total += (raw[i] << 8) | raw[i + 1]

    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)

    return (~total) & 0xFFFF


def reassemble_stream(segments, capacity):
    """Reassemble out-of-order and overlapping segments within [0, capacity)."""
    if capacity < 0:
        raise ValueError("capacity must be non-negative")

    buffer = {}
    for index, text in segments:
        start = max(0, index)
        end = min(capacity, index + len(text))
        if start >= end:
            continue
        for pos in range(start, end):
            buffer[pos] = text[pos - index]

    assembled_len = 0
    while assembled_len < capacity and assembled_len in buffer:
        assembled_len += 1

    contiguous_text = "".join(buffer[i] for i in range(assembled_len))
    unassembled_bytes = sum(1 for pos in buffer if pos >= assembled_len)
    return contiguous_text, unassembled_bytes


def simulate_arq_window(total_packets, window_size, drop_once):
    """Simulate synchronous Go-Back-N ARQ for packets 0..total_packets - 1."""
    if window_size <= 0:
        raise ValueError("window_size must be positive")
    if total_packets <= 0:
        return 0

    remaining_drops = {pkt for pkt in drop_once if 0 <= pkt < total_packets}
    base = 0
    transmissions = 0
    while base < total_packets:
        end = min(base + window_size, total_packets)
        transmissions += end - base
        next_base = end
        for pkt in range(base, end):
            if pkt in remaining_drops:
                remaining_drops.remove(pkt)
                next_base = pkt
                break
        base = next_base
    return transmissions
