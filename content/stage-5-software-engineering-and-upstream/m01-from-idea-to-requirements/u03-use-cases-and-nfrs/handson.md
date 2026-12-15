# Check use cases and NFR budgets locally

From this unit folder, run:

```sh
python3 -m unittest discover -s tests -p test_practice.py
```

Expect `OK` after implementing all three functions in `exercises/practice.py`.

Then run this quick error-budget comparison in Python:

```python
for nines in (99.0, 99.9, 99.99):
    print(f"{nines}% -> {round(43200 * (1 - nines / 100), 2)} min/month")
```

Notice how each additional nine divides the allowed monthly downtime by 10.

## Done

- [ ] All unit tests in `test_practice.py` pass.
- [ ] I calculated and compared monthly error budgets for three availability targets.
