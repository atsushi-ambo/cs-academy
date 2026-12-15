# Validate ADRs locally

From this unit folder, run:

```sh
python3 -m unittest discover -s tests -p test_practice.py
```

Expect `OK` after implementing all three functions in `exercises/practice.py`.

Next, trace a superseding chain in Python:

```python
chain = {1: 2, 2: 5}
cur = 1
while cur in chain:
    cur = chain[cur]
print("Active ADR:", cur)
```

Expect `Active ADR: 5`.

## Done

- [ ] All unit tests in `test_practice.py` pass.
- [ ] I traced an ADR superseding chain and verified the active record.
