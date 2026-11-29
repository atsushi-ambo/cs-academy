# Hands-on

Save this example as `experiment.py` in a scratch folder.
Run `python3 experiment.py` from that folder.

```python
def collect(label, labels=None):
    if labels is None:
        labels = []
    labels.append(label)
    return labels

print(collect("db"))
print(collect("api"))
```

Expected output

```text
['db']
['api']
```

Change labels=None in the definition to labels=[]. Run again and look for a label from the first call.

Expected output after the change

```text
['db']
['db', 'api']
```

Check that you can predict both outputs and explain what changed.
If the scratch folder is a Git repository, commit your experiment there as a record.
