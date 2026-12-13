# Hands-on: Daily revenue range queries

Save this script as `revenue_ranges.py` in a scratch directory and run `python3 revenue_ranges.py`.

```python
daily = [120, 85, 200, 150, 95, 310, 180]
prefix = [0]
for x in daily:
    prefix.append(prefix[-1] + x)

for label, (l, r) in [("Mon-Wed", (0, 2)), ("Thu-Sun", (3, 6)), ("Full week", (0, 6))]:
    print(f"{label}: {prefix[r + 1] - prefix[l]}")
```

Expected output:

```text
Mon-Wed: 405
Thu-Sun: 735
Full week: 1140
```

Add a query for `"Tue-Fri"` (`(1, 4)`) and predict the result before running again.
