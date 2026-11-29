# Hands-on

Save this example as `experiment.py` in a scratch folder.
Run `python3 experiment.py` from that folder.

```python
def label(delay):
    if delay >= 10:
        return "slow"
    return "ok"

print(label(9))
print(label(10))
```

Expected output

```text
ok
slow
```

Remove the final return from label. Predict both lines before you run again.

Expected output after the change

```text
None
slow
```

Check that you can predict both outputs and explain what changed.
If the scratch folder is a Git repository, commit your experiment there as a record.
