# Hands-on: Check what the default replaces

Use Python 3.9 or newer. Save this script as `check.py` in your own practice folder.

```python
count = 0
print(count or 10)
print(count is None)
```

Run `python3 check.py`. Expect this output.

```text
10
False
```

Change `count = 0` to `count = None`. Run the file again.

```text
10
True
```

Restore the original line and run the file again.

- [ ] I matched both outputs.
- [ ] I can explain the difference.
- [ ] I saved the restored script.
