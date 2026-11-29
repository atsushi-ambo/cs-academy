# Hands-on: Check a signed byte offset

Use Python 3.9 or newer. Save this script as `check.py` in your own practice folder.

```python
offset = -9
block_size = 8
print(divmod(offset, block_size))
```

Run `python3 check.py`. Expect this output.

```text
(-2, 7)
```

Change `offset = -9` to `offset = -8`. Run the file again.

```text
(-1, 0)
```

Restore the original line and run the file again.

- [ ] I matched both outputs.
- [ ] I can explain the difference.
- [ ] I saved the restored script.
