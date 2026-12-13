# Hands-on: Rolling latency monitor

Save this script as `moving_avg.py` in a scratch directory and run `python3 moving_avg.py`.

```python
latencies = [12, 15, 14, 40, 18, 16, 15]
k = 3
window = sum(latencies[:k])
avgs = [round(window / k, 2)]
for i in range(k, len(latencies)):
    window += latencies[i] - latencies[i - k]
    avgs.append(round(window / k, 2))

print("rolling averages:", avgs)
print("peak average:", max(avgs))
```

Expected output:

```text
rolling averages: [13.67, 23.0, 24.0, 24.67, 16.33]
peak average: 24.67
```

Change `k` to `4` and predict how many averages will be printed before running again.
