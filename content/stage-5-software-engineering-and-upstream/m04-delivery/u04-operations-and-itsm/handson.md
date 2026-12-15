# Calculate ITSM incident metrics locally

From this unit folder, run:

```sh
python3 -m unittest discover -s tests -p test_practice.py
```

Expect `OK` after implementing all three functions in `exercises/practice.py`.

Next, compute MTTR and SLA breaches for a small incident log in Python:

```python
from solutions.practice import incident_metrics
incidents = [
    {"id": "INC-101", "priority": "P1", "detected_min": 0, "resolved_min": 45},
    {"id": "INC-102", "priority": "P1", "detected_min": 100, "resolved_min": 175},
]
print(incident_metrics(incidents, {"P1": 60, "P2": 240}))
```

Expect `{'mttr': 60.0, 'breached_ids': ['INC-102']}`.

## Done

- [ ] All unit tests in `test_practice.py` pass.
- [ ] I computed MTTR and identified SLA breaches on a sample incident log.
