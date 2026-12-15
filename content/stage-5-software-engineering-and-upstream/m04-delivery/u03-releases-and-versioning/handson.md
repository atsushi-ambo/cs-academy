# Compute a SemVer release locally

From this unit folder, run:

```sh
python3 -m unittest discover -s tests -p test_practice.py
```

Expect `OK` after implementing all three functions in `exercises/practice.py`.

Next, compute a release bump and changelog in Python:

```python
from solutions.practice import next_version, build_changelog
commits = ["fix: handle null token", "feat: export CSV"]
print("Next:", next_version("1.4.2", commits))
print("Log:", build_changelog(commits))
```

Expect `Next: 1.5.0`.

## Done

- [ ] All unit tests in `test_practice.py` pass.
- [ ] I generated a next SemVer version and changelog from Conventional Commits.
