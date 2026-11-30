# Reproduce a review claim at home

From this unit folder, run `python3 -m unittest discover -s tests -p test_practice.py`.
After saving all three completed definitions in `exercises/practice.py`, expect `OK`.

Save this as `review_demo.py` in a scratch folder. Run `python3 review_demo.py`.

```python
used = 90
actual = used > 90
print("alert", actual)
```

Expect `alert False`. Change > to >= and run again. Expect `alert True`.
Write a note with the observed result and the required one in your scratch file.
If you track learning snippets with Git, commit the demo there.

## Done

- [ ] My practice tests report OK.
- [ ] I ran the demo and checked the result after one change.
