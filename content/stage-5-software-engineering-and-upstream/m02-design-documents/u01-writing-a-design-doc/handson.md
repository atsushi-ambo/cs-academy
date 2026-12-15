# Lint a design doc locally

From this unit folder, run:

```sh
python3 -m unittest discover -s tests -p test_practice.py
```

Expect `OK` after implementing all three functions in `exercises/practice.py`.

Next, run a quick heading check on a markdown skeleton:

```python
doc = "## Context\n## Goals\n## Non-Goals\n## Proposed Design\n## Alternatives\n## Risks\n"
headings = [line[3:].strip() for line in doc.splitlines() if line.startswith("## ")]
print("Sections:", len(headings), headings)
```

Expect 6 sections printed in order.

## Done

- [ ] All unit tests in `test_practice.py` pass.
- [ ] I verified the 6 core headings of a design doc template.
