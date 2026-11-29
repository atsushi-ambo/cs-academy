# Hands-on

Save this example as `experiment.py` in a scratch folder.
Run `python3 experiment.py` from that folder.

```python
try:
    count = int("12")
except ValueError:
    print("bad count")
else:
    print(count)
finally:
    print("finished")
```

Expected output

```text
12
finished
```

Change "12" to "many". Predict which branch runs. Check whether cleanup still happens.

Expected output after the change

```text
bad count
finished
```

Check that you can predict both outputs and explain what changed.
If the scratch folder is a Git repository, commit your experiment there as a record.
