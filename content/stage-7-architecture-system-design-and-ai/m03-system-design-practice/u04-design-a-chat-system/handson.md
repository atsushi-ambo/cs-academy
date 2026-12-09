# Hands-on · inspect a JSON chat event stream

This is optional. Run Python 3 in your terminal to replay a short stream of chat messages, receipts, and heartbeats serialized as JSON.

```sh
python3 -c '
import json
events = [
    {"type": "msg", "channel": "c1", "seq": 1, "from": "alice", "text": "hi"},
    {"type": "receipt", "seq": 1, "status": "read"},
    {"type": "receipt", "seq": 1, "status": "delivered"},
    {"type": "heartbeat", "user": "alice", "ts": 100},
]
for ev in events:
    print(json.dumps(ev))
'
```

Notice that the third event (`delivered`) arrives after `read`. A monotonic receipt handler ignores that late downgrade while keeping `seq: 1` at `read`.

- [ ] Run the snippet and inspect the JSON lines.
- [ ] Add a second message with `seq: 2` and trace what `sync_inbox(messages, last_seen_seq=1)` would return.
