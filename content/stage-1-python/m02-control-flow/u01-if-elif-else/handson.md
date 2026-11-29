# Hands-on: Check the critical boundary

Use Python 3.9 or newer. Save this script as `check.py` in your own practice folder.

```python
used = 95
if used >= 95:
    print("critical")
elif used >= 80:
    print("warning")
else:
    print("ok")
```

Run `python3 check.py`. Expect this output.

```text
critical
```

Change `used >= 95` to `used > 95`. Run the file again.

```text
warning
```

Restore the original line and run the file again.

- [ ] I matched both outputs.
- [ ] I can explain the difference.
- [ ] I saved the restored script.
