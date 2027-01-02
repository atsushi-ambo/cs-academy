# Terminal Lab: Parse SSE Streams & Simulate Backpressure

Run these self-contained Python experiments in your macOS or Linux terminal using `python3`. No network access or extra packages are required.

## Step 1: Parse a multi-event SSE wire stream

```sh
python3 - <<'EOF'
def parse_sse_stream(raw_text):
    events = []
    for block in raw_text.replace("\r\n", "\n").split("\n\n"):
        event, event_id, data_lines = "message", None, []
        for line in block.split("\n"):
            if not line or line.startswith(":"):
                continue
            if ":" in line:
                field, value = line.split(":", 1)
                if value.startswith(" "):
                    value = value[1:]
            else:
                field, value = line, ""
            if field == "event":
                event = value
            elif field == "id":
                event_id = value
            elif field == "data":
                data_lines.append(value)
        if data_lines:
            events.append({"event": event, "data": "\n".join(data_lines), "id": event_id})
    return events

sample = ": heartbeat\r\n\r\nevent: deploy\r\nid: 1\r\ndata: started\r\ndata:  indented\r\n\r\ndata: done\r\n\r\n"
for item in parse_sse_stream(sample):
    print(item)
EOF
```

Expected output:

```text
{'event': 'deploy', 'data': 'started\n indented', 'id': '1'}
{'event': 'message', 'data': 'done', 'id': None}
```

Notice how the `: heartbeat` comment disappeared, the two `data:` lines joined with `\n`, and `" indented"` kept its second leading space.

## Step 2: Compare all three backpressure policies

```sh
python3 - <<'EOF'
def apply_backpressure(queue, incoming, max_size, policy):
    if max_size <= 0:
        raise ValueError("max_size must be positive")
    if policy not in ("drop_newest", "drop_oldest", "reject"):
        raise ValueError(f"Unknown policy: {policy}")
    q = list(queue)
    accepted = 0
    dropped = 0
    for item in incoming:
        if len(q) < max_size:
            q.append(item)
            accepted += 1
        elif policy == "drop_oldest":
            q.pop(0)
            q.append(item)
            accepted += 1
            dropped += 1
        else:
            dropped += 1
    return {"queue": q, "accepted": accepted, "dropped": dropped}

base = ["m1", "m2"]
for policy in ("drop_newest", "drop_oldest", "reject"):
    print(policy, "->", apply_backpressure(base, ["m3", "m4"], 2, policy))
print("original unchanged:", base)
EOF
```

Expected output:

```text
drop_newest -> {'queue': ['m1', 'm2'], 'accepted': 0, 'dropped': 2}
drop_oldest -> {'queue': ['m3', 'm4'], 'accepted': 2, 'dropped': 2}
reject -> {'queue': ['m1', 'm2'], 'accepted': 0, 'dropped': 2}
original unchanged: ['m1', 'm2']
```

## Step 3: 壊して観察する (Break and observe)

1. In Step 1, remove the `if data_lines:` guard and re-run. Observe the bogus empty `{'event': 'message', 'data': '', 'id': None}` events emitted for the heartbeat comment and trailing blank block.
2. In Step 1, replace `if value.startswith(" "): value = value[1:]` with `value = value.lstrip()` and notice how `" indented"` loses its intentional leading space.
3. In Step 2, change `q = list(queue)` to `q = queue` and observe how `original unchanged:` is actually mutated to `['m3', 'm4']`!

## Checklist

- [ ] You verified multi-line `data:` joining and single-space stripping in Step 1.
- [ ] You compared `drop_newest`, `drop_oldest`, and `reject` outputs in Step 2.
- [ ] You ran the three 壊して観察する experiments and understood each failure mode.
