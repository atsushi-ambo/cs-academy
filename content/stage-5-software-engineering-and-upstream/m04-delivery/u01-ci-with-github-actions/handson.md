# Simulate a CI workflow locally

From this unit folder, run:

```sh
python3 -m unittest discover -s tests -p test_practice.py
```

Expect `OK` after implementing all three functions in `exercises/practice.py`.

Next, test scheduling a 4-job workflow in Python:

```python
from solutions.practice import workflow_waves
jobs = {"lint": [], "test": [], "build": ["lint", "test"], "release": ["build"]}
print(workflow_waves(jobs))
```

Expect `[['lint', 'test'], ['build'], ['release']]`.

## Done

- [ ] All unit tests in `test_practice.py` pass.
- [ ] I verified the parallel execution waves of a multi-job CI pipeline.
