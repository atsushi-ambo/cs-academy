# TCP flow control and congestion control (sliding window and AIMD)

## Why this matters

A fast sender can overwhelm either the receiver's socket buffer or the shared routers along the network path. TCP solves both hazards separately using two independent windows (`rwnd` and `cwnd`), sending at most `min(cwnd, rwnd)` unacknowledged bytes at any moment.

## Sliding window and AIMD phases

```text
Sender limit = min(cwnd, rwnd)

cwnd
 ^      /  (slow start: x2 per RTT)
 |     /
 |----/------------- ssthresh
 |   /      /\   /\  (congestion avoidance: +1/RTT, loss -> /2)
 |  /      /  \ /  \
 +-------------------------> RTT
```

During **slow start** (`cwnd < ssthresh`), `cwnd` doubles each RTT. Once `cwnd >= ssthresh`, TCP enters **congestion avoidance** and increases `cwnd` linearly (+1 MSS per RTT), halving on 3 duplicate ACKs or dropping to `1` on a timeout.

## Example

```python
cwnd, ssthresh = 1, 4
for _ in range(4):
    cwnd = cwnd * 2 if cwnd < ssthresh else cwnd + 1
print(cwnd)
```

`cwnd` grows `1 -> 2 -> 4` via slow start, then shifts to `+1` linear growth to reach `5`.

## Common mistakes

- Confusing flow control (`rwnd`, protecting the receiver buffer) with congestion control (`cwnd`, protecting intermediate routers).
- Moving `send_base` backward when delayed or duplicate older ACKs arrive out of order.
- Treating a full retransmission timeout the same as 3 duplicate ACKs (timeout resets `cwnd = 1`, while 3 duplicate ACKs halves `cwnd` to `ssthresh`).

## At work

Understanding `cwnd`, `rwnd`, and AIMD explains why a small `SO_RCVBUF` caps throughput even on a 10 Gbps link, and why even 1% packet loss dramatically throttles high-BDP (bandwidth-delay product) WAN transfers.

## Summary

Send at most `min(cwnd, rwnd)` bytes in flight, advance the sliding window monotonically on new cumulative ACKs, and adapt `cwnd` using slow start plus AIMD.

### Model answer

Flow control uses the receiver-advertised receive window (rwnd) to keep from overflowing the peer's buffer, whereas congestion control uses the sender-estimated congestion window (cwnd) to avoid overloading network routers, capping in-flight data at min(cwnd, rwnd). Under AIMD, three duplicate ACKs signal mild loss so TCP halves cwnd to ssthresh, while a timeout signals severe congestion and drops cwnd all the way to 1 MSS.
