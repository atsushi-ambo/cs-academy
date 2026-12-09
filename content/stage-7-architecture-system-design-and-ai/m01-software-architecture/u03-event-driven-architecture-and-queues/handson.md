# Hands-on · simulate backpressure, backoff, and a DLQ

This is optional. Use any terminal with Python 3 installed.

## 1. Watch a bounded queue apply backpressure

```sh
python3 -c '
from collections import deque
q = deque()
cap = 2
for op in [("enq", "a"), ("enq", "b"), ("enq", "c"), ("deq", None), ("enq", "d")]:
    if op[0] == "enq":
        if len(q) < cap:
            q.append(op[1]); print("accepted", op[1])
        else:
            print("rejected", op[1])
    else:
        print("dequeued", q.popleft() if q else "empty")
'
```

Expect `c` to be rejected while the queue is full, and `d` to be accepted after `a` is dequeued.

## 2. Print a capped exponential backoff schedule

```sh
python3 -c '
for attempt in range(6):
    print(f"attempt {attempt}: wait {min(1 * (2 ** attempt), 16)}s")
'
```

Verify that delays double (`1, 2, 4, 8, 16`) and stay capped at `16s`.

- [ ] Run the bounded queue simulation and confirm `c` is rejected.
- [ ] Run the backoff schedule and verify the cap at attempt 4 and 5.
