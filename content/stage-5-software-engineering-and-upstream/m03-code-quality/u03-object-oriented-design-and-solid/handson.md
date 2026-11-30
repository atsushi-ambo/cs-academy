# Try a formatter at home

From this unit folder, run `python3 -m unittest discover -s tests -p test_practice.py`.
After saving all three completed definitions in `exercises/practice.py`, expect `OK`.

Save this as `format_demo.py` in a scratch folder. Run `python3 format_demo.py`.

```python
class Formatter:
    def format(self, message):
        return "ops: " + message

print("log " + Formatter().format("db"))
```

Expect `log ops: db`. Change the method to return 1. Run again and look for `TypeError`.
Restore the string result. If you track learning snippets with Git, commit the scratch demo there.

## Done

- [ ] My practice tests report OK.
- [ ] I ran the demo and checked the result after one change.
