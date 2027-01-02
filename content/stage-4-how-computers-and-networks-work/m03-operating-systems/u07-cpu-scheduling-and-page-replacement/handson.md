# Terminal Lab: CPU Scheduling and Belady's Anomaly

Run this lab in your terminal using `python3`. You will compare Round Robin quanta, verify SJF optimality, and observe **Belady's anomaly** where giving FIFO *more* RAM actually causes *more* page faults.

## Step 1: Compare Round Robin quanta and SJF

```sh
python3 - <<'EOF'
from collections import deque

def rr(jobs, quantum):
    q = deque([name, burst] for name, burst in jobs)
    t = 0
    done = []
    while q:
        name, rem = q.popleft()
        run = min(rem, quantum)
        t += run
        rem -= run
        if rem > 0:
            q.append([name, rem])
        else:
            done.append((name, t))
    return done

def avg_turnaround(schedule):
    return round(sum(t for _, t in schedule) / len(schedule), 2)

jobs = [("batch", 10), ("ui", 2), ("api", 4)]
for q in [1, 2, 4, 10]:
    sched = rr(jobs, q)
    print(f"RR q={q:>2}: {sched}  avg_turnaround={avg_turnaround(sched)}")

sjf = sorted(jobs, key=lambda x: x[1])
print("SJF order:", [(n, b) for n, b in sjf], "avg=", avg_turnaround(rr(sjf, 100)))
EOF
```

Expected highlights:
- `RR q=10` suffers the convoy effect because `batch` finishes first at `10`, pushing `ui` to `12` and `api` to `16`.
- `SJF` runs `ui`, `api`, `batch` and cuts the average turnaround time sharply to `8.0`.

## Step 2: Observe Belady's anomaly across FIFO, LRU, and OPT

```sh
python3 - <<'EOF'
from collections import OrderedDict, deque

def faults(pages, cap, policy):
    count = 0
    if policy == "fifo":
        q, mem = deque(), set()
        for p in pages:
            if p not in mem:
                count += 1
                if len(q) == cap:
                    mem.remove(q.popleft())
                q.append(p)
                mem.add(p)
    elif policy == "lru":
        cache = OrderedDict()
        for p in pages:
            if p in cache:
                cache.move_to_end(p)
            else:
                count += 1
                if len(cache) == cap:
                    cache.popitem(last=False)
                cache[p] = True
    else:
        mem = set()
        for i, p in enumerate(pages):
            if p not in mem:
                count += 1
                if len(mem) == cap:
                    victim = max(
                        mem,
                        key=lambda x: next((j for j in range(i + 1, len(pages)) if pages[j] == x), float("inf")),
                    )
                    mem.remove(victim)
                mem.add(p)
    return count

seq = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
for cap in [3, 4]:
    print(f"cap={cap}:", {pol: faults(seq, cap, pol) for pol in ("fifo", "lru", "opt")})
EOF
```

Watch the `fifo` number as `cap` grows from `3` to `4`: it jumps from **9** faults up to **10** faults! Meanwhile `lru` and `opt` never get worse when given more frames.

## Step 3: 壊して観察する (Break and observe)

1. In Step 2, comment out `cache.move_to_end(p)` inside the `lru` branch and rerun. Observe that `lru` now produces the exact same `9` and `10` anomaly as `fifo`!
2. In Step 1, change `if rem > 0:` to `if rem >= 0:` (hit `Ctrl+C` right away after confirming it hangs). Why did the loop stop advancing?

## Checklist

- [ ] You saw `SJF` achieve `avg= 8.0` compared to FIFO's convoy effect.
- [ ] You observed FIFO jump from `9` faults (`cap=3`) to `10` faults (`cap=4`).
- [ ] You broke `cache.move_to_end(p)` and saw LRU collapse into FIFO.
