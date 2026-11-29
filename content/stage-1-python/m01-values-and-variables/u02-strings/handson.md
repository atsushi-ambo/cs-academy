# Hands-on: Test the log format with an extra pipe

Use Python 3.9 or newer. Save this script as `check.py` in your own practice folder.

```python
fields = "WARN|cache|slow|west".split("|", 2)
print(fields[2])
```

Run `python3 check.py`. Expect this output.

```text
slow|west
```

Change `split("|", 2)` to `split("|")`. Run the file again.

```text
slow
```

Restore the original line and run the file again.

- [ ] I matched both outputs.
- [ ] I can explain the difference.
- [ ] I saved the restored script.
