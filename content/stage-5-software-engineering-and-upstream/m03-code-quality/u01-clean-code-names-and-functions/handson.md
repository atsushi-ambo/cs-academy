# Inspect a retry label at home

From this unit folder, run `python3 -m unittest discover -s tests -p test_practice.py`.
After saving all three completed definitions in `exercises/practice.py`, expect `OK`.

Save this as `retry_demo.py` in a scratch folder. Run `python3 retry_demo.py`.

```python
attempts = 2
cap = 3
can_retry = attempts < cap
print("retry" if can_retry else "stop")
```

It prints `retry`. Replace < with > and run again. It prints `stop` for a job below the cap.
Restore the check. If you track learning snippets with Git, commit the scratch demo there.

## Done

- [ ] My practice tests report OK.
- [ ] I ran the demo and checked the result after one change.
