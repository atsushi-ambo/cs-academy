# Hands-on · trace TCP AIMD sawtooth and sliding windows

This is optional. Use any terminal with Python 3 installed.

## 1. Watch slow start transition into the AIMD sawtooth

```sh
python3 -c '
cwnd, ssthresh = 1, 8
for rtt, ev in enumerate(["ack", "ack", "ack", "ack", "ack", "dup_ack", "ack", "timeout"], 1):
    if ev == "dup_ack":
        ssthresh = max(2, cwnd // 2); cwnd = ssthresh
    elif ev == "timeout":
        ssthresh = max(2, cwnd // 2); cwnd = 1
    else:
        cwnd = cwnd * 2 if cwnd < ssthresh else cwnd + 1
    print(f"rtt={rtt} ev={ev:7s} cwnd={cwnd:2d} ssthresh={ssthresh}")
'
```

Observe doubling (`2, 4, 8`), linear `+1` (`9, 10`), halving on `dup_ack` (`5`), and reset to `1` on `timeout`.

## 2. Watch two competing AIMD flows converge

```sh
python3 -c '
a, b, cap = 12, 2, 14
for step in range(1, 7):
    if a + b <= cap:
        a += 1; b += 1
    else:
        a //= 2; b //= 2
    print(f"step={step}: a={a} b={b} diff={abs(a - b)}")
'
```

Notice how multiplicative decrease shrinks the larger flow faster while additive increase moves them equally, narrowing `diff`.

- [ ] Run the AIMD sawtooth script and compare `dup_ack` vs `timeout`.
- [ ] Run the two-flow fairness script and confirm `diff` shrinks over iterations.
