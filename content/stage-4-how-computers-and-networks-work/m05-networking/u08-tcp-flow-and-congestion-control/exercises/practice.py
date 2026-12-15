def effective_window_bytes(cwnd_mss, rwnd_bytes, mss_bytes, bytes_in_flight):
    raise NotImplementedError


def simulate_tcp_aimd(events, initial_cwnd, initial_ssthresh):
    raise NotImplementedError


def sliding_window_trace(total_packets, window_size, ack_events):
    raise NotImplementedError
