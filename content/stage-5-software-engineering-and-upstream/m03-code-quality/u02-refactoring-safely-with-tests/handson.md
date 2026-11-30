# Check a refactor at home

From this unit folder, run `python3 -m unittest discover -s tests -p test_practice.py`.
After saving all three completed definitions in `exercises/practice.py`, expect `OK`.

Save this as `page_demo.py` in a scratch folder. Run `python3 page_demo.py`.

```python
def page_required(minutes, acknowledged):
    return minutes >= 5 and not acknowledged

print(page_required(5, False))
```

Expect `True`. Change >= to > and run it again. Expect `False`.
Restore the comparison. If you track learning snippets with Git, commit the scratch demo there.

## Done

- [ ] My practice tests report OK.
- [ ] I ran the demo and checked the result after one change.
