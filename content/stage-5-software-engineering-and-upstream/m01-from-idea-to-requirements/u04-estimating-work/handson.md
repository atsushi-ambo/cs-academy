# Estimate a small feature locally

From this unit folder, run:

```sh
python3 -m unittest discover -s tests -p test_practice.py
```

Expect `OK` after implementing all three functions in `exercises/practice.py`.

Then run this quick PERT summary in Python:

```python
import math
tasks = [(1, 2, 3), (2, 4, 10), (1, 1, 2)]
exp = sum((o + 4 * m + p) / 6 for o, m, p in tasks)
sd = math.sqrt(sum(((p - o) / 6) ** 2 for o, m, p in tasks))
print(f"Total expected: {exp:.2f}d (+/- {sd:.2f}d)")
```

Notice how the middle task dominates the total standard deviation.

## Done

- [ ] All unit tests in `test_practice.py` pass.
- [ ] I ran the PERT script and identified which task contributed the most uncertainty.
