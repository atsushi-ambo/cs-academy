# Hands-on: Conference room scheduler

Save this script as `schedule.py` in a scratch directory and run `python3 schedule.py`.

```python
meetings = [[9, 11], [10, 12], [13, 15], [11, 14]]
ordered = sorted(meetings, key=lambda x: x[0])
merged = [ordered[0][:]]
for s, e in ordered[1:]:
    if s <= merged[-1][1]:
        merged[-1][1] = max(merged[-1][1], e)
    else:
        merged.append([s, e])

starts = sorted(s for s, _ in meetings)
ends = sorted(e for _, e in meetings)
rooms = peak = e_idx = 0
for s in starts:
    while ends[e_idx] <= s:
        rooms -= 1
        e_idx += 1
    rooms += 1
    peak = max(peak, rooms)

print("busy blocks:", merged)
print("rooms needed:", peak)
```

Expected output:

```text
busy blocks: [[9, 15]]
rooms needed: 2
```

Add `[10, 13]` to `meetings` and predict the new `rooms needed` value before running again.
