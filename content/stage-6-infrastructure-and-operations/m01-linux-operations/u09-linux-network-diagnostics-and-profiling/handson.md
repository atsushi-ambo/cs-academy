# Terminal Lab: Analyze NIC Deltas, Socket Queues & Folded Stacks

Run these self-contained Python experiments in your macOS or Linux terminal using `python3`. On a Linux host, you can inspect real snapshots with `ethtool -S <iface>` and `ss -tan` (read-only).

## Step 1: Detect positive NIC drop deltas

```sh
python3 - <<'EOF'
def detect_nic_drops(before_stats, after_stats):
    positive = {}
    for key in set(before_stats) | set(after_stats):
        if key.endswith("dropped") or key.endswith("errors"):
            delta = after_stats.get(key, 0) - before_stats.get(key, 0)
            if delta < 0:
                raise ValueError(f"Counter decreased for {key}: {delta}")
            if delta > 0:
                positive[key] = delta
    return {"has_drops": bool(positive), "deltas": dict(sorted(positive.items()))}

before = {"rx_packets": 12000, "rx_dropped": 4, "rx_missed_errors": 10, "tx_dropped": 0}
after  = {"rx_packets": 18500, "rx_dropped": 4, "rx_missed_errors": 19, "tx_dropped": 2, "rx_crc_errors": 1}
print(detect_nic_drops(before, after))
EOF
```

Expected output:

```text
{'has_drops': True, 'deltas': {'rx_crc_errors': 1, 'rx_missed_errors': 9, 'tx_dropped': 2}}
```

Notice `rx_packets` is ignored and `rx_dropped` is omitted because its delta is `0`.

## Step 2: Summarize socket states and find hot CPU frames

```sh
python3 - <<'EOF'
def summarize_socket_states(sockets):
    counts = {}
    congested = 0
    for sock in sockets:
        st = sock["state"]
        counts[st] = counts.get(st, 0) + 1
        if sock["recv_q"] > 0 or sock["send_q"] > 0:
            congested += 1
    return {"counts": dict(sorted(counts.items())), "congested": congested}

def find_hot_frames(stack_samples, top_k):
    if top_k < 1:
        raise ValueError("top_k must be at least 1")
    counts = {}
    total = 0
    for sample in stack_samples:
        frames = [p.strip() for p in sample.split(";") if p.strip()]
        if not frames:
            continue
        leaf = frames[-1]
        counts[leaf] = counts.get(leaf, 0) + 1
        total += 1
    if total == 0:
        return []
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [(f, round(100.0 * c / total, 1)) for f, c in ranked[:top_k]]

sockets = [
    {"state": "LISTEN", "recv_q": 0, "send_q": 0},
    {"state": "ESTAB", "recv_q": 4096, "send_q": 0},
    {"state": "ESTAB", "recv_q": 0, "send_q": 512},
    {"state": "CLOSE-WAIT", "recv_q": 0, "send_q": 0},
]
stacks = [
    "main;serve;parse;decode_utf8",
    "main;serve;parse;decode_utf8",
    "main;serve;compress;",
    "   ",
    "main;health",
]
print("sockets:", summarize_socket_states(sockets))
print("hot:", find_hot_frames(stacks, 2))
EOF
```

Expected output:

```text
sockets: {'counts': {'CLOSE-WAIT': 1, 'ESTAB': 2, 'LISTEN': 1}, 'congested': 2}
hot: [('decode_utf8', 50.0), ('compress', 25.0)]
```

## Step 3: 壊して観察する (Break and observe)

1. In Step 1, set `after["rx_dropped"] = 2` (lower than `before["rx_dropped"] = 4`) and re-run. Observe the `ValueError` protecting you from silent counter resets.
2. In Step 2, change `or` to `and` inside `summarize_socket_states` and observe `congested` falsely drop from `2` to `0`.
3. In Step 2, change `leaf = frames[-1]` to `leaf = frames[0]` and observe how `main` swallows the entire profile at `100.0%`!

## Checklist

- [ ] You verified positive-only sorted deltas in Step 1.
- [ ] You inspected socket state counts and `congested` count in Step 2.
- [ ] You ran the three 壊して観察する experiments and understood each failure mode.
