# Solutions

## `effective_window_bytes`

Converting `cwnd_mss * mss_bytes` into bytes and taking `min(..., rwnd_bytes)` enforces both congestion control and receiver flow control simultaneously. Subtracting `bytes_in_flight` and clamping at `0` handles the case where a shrinking `rwnd` temporarily exceeds remaining headroom in O(1) time and O(1) space.

## `simulate_tcp_aimd`

Each event updates `(cwnd, ssthresh)`: slow start doubles while `cwnd < ssthresh`, congestion avoidance adds `1` once `cwnd >= ssthresh`, `"dup_ack"` performs multiplicative decrease (`ssthresh = max(2, cwnd // 2)`, `cwnd = ssthresh`), and `"timeout"` drops `cwnd` to `1`. For `e` events, time and extra space are O(e).

## `sliding_window_trace`

Tracking `send_base` (oldest unacknowledged packet) and `next_seq` (next unsent packet) lets the sender transmit whenever `next_seq - send_base < window_size`. Clamping `send_base = min(ack_seq, next_seq)` only when `ack_seq > send_base` makes window advancement monotonic and safe against stale ACKs in O(total_packets + len(ack_events)) time.

## Next practice

- Add fast recovery inflation (`+1` per additional duplicate ACK) to `simulate_tcp_aimd`
- Model selective acknowledgments (SACK) blocks inside `sliding_window_trace`
- Convert MSS counts to RTT throughput using bandwidth-delay product
