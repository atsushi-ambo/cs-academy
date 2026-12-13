# Validate a user story locally

From this unit folder, run:

```sh
python3 -m unittest discover -s tests -p test_practice.py
```

Expect `OK` once all three functions in `exercises/practice.py` are implemented.

Next, save a small scratch file `check_story.py` and run `python3 check_story.py`:

```python
story = "As a buyer, I want email receipts so that I can track expenses."
criterion = "Given a completed payment, When checkout finishes, Then an email receipt is sent within 30 seconds."
print("Has benefit:", "so that" in story)
print("Has GWT:", all(k in criterion for k in ("Given", "When", "Then")))
```

Expect both lines to print `True`.

## Done

- [ ] All unit tests in `test_practice.py` pass.
- [ ] I wrote and checked a user story with a measurable acceptance criterion.
