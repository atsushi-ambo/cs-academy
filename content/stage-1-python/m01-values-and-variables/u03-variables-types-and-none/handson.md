# Hands-on: Trace a saved name

Use Python 3.9 or newer. Save this script as `check.py` in your own practice folder.

```python
raw = "5"
saved = raw
raw = int(raw)
print(type(saved))
print(type(raw))
```

Run `python3 check.py`. Expect this output.

```text
<class 'str'>
<class 'int'>
```

Move `saved = raw` below `raw = int(raw)`. Run the file again.

```text
<class 'int'>
<class 'int'>
```

Restore the original line and run the file again.

- [ ] I matched both outputs.
- [ ] I can explain the difference.
- [ ] I saved the restored script.
