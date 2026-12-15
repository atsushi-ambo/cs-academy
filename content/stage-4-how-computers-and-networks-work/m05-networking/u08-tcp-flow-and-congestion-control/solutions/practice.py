def effective_window_bytes(cwnd_mss, rwnd_bytes, mss_bytes, bytes_in_flight):
    if cwnd_mss < 0 or rwnd_bytes < 0 or mss_bytes <= 0 or bytes_in_flight < 0:
        raise ValueError("invalid window parameter")
    limit = min(cwnd_mss * mss_bytes, rwnd_bytes)
    return max(0, limit - bytes_in_flight)


def simulate_tcp_aimd(events, initial_cwnd, initial_ssthresh):
    if initial_cwnd < 1 or initial_ssthresh < 2:
        raise ValueError("invalid initial parameters")

    cwnd = initial_cwnd
    ssthresh = initial_ssthresh
    history = []

    for event in events:
        if event == "ack":
            cwnd = cwnd * 2 if cwnd < ssthresh else cwnd + 1
        elif event == "dup_ack":
            ssthresh = max(2, cwnd // 2)
            cwnd = ssthresh
        elif event == "timeout":
            ssthresh = max(2, cwnd // 2)
            cwnd = 1
        else:
            raise ValueError(f"unknown event: {event}")
        history.append((cwnd, ssthresh))

    return cwnd, ssthresh, history


def sliding_window_trace(total_packets, window_size, ack_events):
    if total_packets < 0 or window_size < 1:
        raise ValueError("invalid sliding window parameter")

    send_base = 1
    next_seq = 1

    def send_available():
        nonlocal next_seq
        sent = []
        while next_seq <= total_packets and (next_seq - send_base) < window_size:
            sent.append(next_seq)
            next_seq += 1
        return sent

    batches = [send_available()]
    for ack_seq in ack_events:
        if ack_seq > send_base:
            send_base = min(ack_seq, next_seq)
        batches.append(send_available())
    return batches
