# Hands-on: Next higher latency spike

Save this script as `spikes.py` in a scratch directory and run `python3 spikes.py`.

```python
latencies = [20, 15, 25, 18, 30, 12]
next_higher = [-1] * len(latencies)
stack = []
for i, ms in enumerate(latencies):
    while stack and latencies[stack[-1]] < ms:
        next_higher[stack.pop()] = ms
    stack.append(i)

print("latencies:  ", latencies)
print("next_higher:", next_higher)
```

Expected output:

```text
latencies:   [20, 15, 25, 18, 30, 12]
next_higher: [25, 25, 30, 30, -1, -1]
```

Modify the script to record how many samples ahead the next higher spike occurs (`i - idx`) instead of its value.
