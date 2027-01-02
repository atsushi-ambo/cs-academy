def internet_checksum(data):
    """Compute the RFC 1071 16-bit one's complement Internet checksum.

    Args:
        data: bytes, bytearray, or sequence of byte integers in 0..255.

    Returns:
        Integer checksum in range 0..0xFFFF.

    Raises:
        ValueError: If any integer element is outside 0..255.
    """
    raise NotImplementedError("Implement internet_checksum")


def reassemble_stream(segments, capacity):
    """Reassemble out-of-order and overlapping segments within [0, capacity).

    Clamping & overlap rules:
        - Each segment (index, text) is clamped to [max(0, index),
          min(capacity, index + len(text))). Segments outside [0, capacity)
          are ignored.
        - If multiple segments write to the same offset, the later segment in
          ``segments`` wins.
        - ``contiguous_text`` is the prefix starting at index 0 with no gaps.
        - ``unassembled_bytes`` is the count of buffered bytes at indices
          >= len(contiguous_text) and < capacity.

    Returns:
        Tuple (contiguous_text, unassembled_bytes).

    Raises:
        ValueError: If capacity < 0.
    """
    raise NotImplementedError("Implement reassemble_stream")


def simulate_arq_window(total_packets, window_size, drop_once):
    """Simulate synchronous Go-Back-N ARQ for packets 0..total_packets - 1.

    Each round transmits packets [base, min(base + window_size, total_packets)).
    IDs in ``drop_once`` (inside 0..total_packets - 1) are dropped on their
    FIRST transmission only; the earliest drop in a round stops the cumulative
    ACK so the next round restarts from that packet ID.

    Returns:
        Total number of packet transmissions (0 if total_packets <= 0).

    Raises:
        ValueError: If window_size <= 0.
    """
    raise NotImplementedError("Implement simulate_arq_window")
