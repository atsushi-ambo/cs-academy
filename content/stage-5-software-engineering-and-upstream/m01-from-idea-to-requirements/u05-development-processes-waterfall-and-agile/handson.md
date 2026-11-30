# Replay a help-desk plan at home

From this unit folder, run `python3 -m unittest discover -s tests -p test_practice.py`.
After you save all three completed definitions in `exercises/practice.py`, expect `OK`.

Save this as `plan_demo.py` in a scratch folder. Run `python3 plan_demo.py`.

```python
backlog = [("group calls", 3), ("print list", 2)]
left = 4
for name, points in backlog:
    if points > left:
        break
    print(name)
    left -= points
```

Expect one line, `group calls`. Set left to 5 and run again. Expect `print list` on the second line.
If you track your learning snippets with Git, commit the scratch demo in that repository.

## Done

- [ ] My practice tests report OK.
- [ ] I ran the demo and checked the result after one change.
