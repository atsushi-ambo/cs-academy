# Hands-on: Permission audit

Save this script as `audit.py` in a scratch directory and run `python3 audit.py`.

```python
required = {"read", "write", "deploy"}
granted = {"read", "audit", "deploy"}

missing = sorted(required - granted)
extra = sorted(granted - required)
compliant = required <= granted

print("missing:", missing)
print("extra:", extra)
print("compliant:", compliant)
```

Expected output:

```text
missing: ['write']
extra: ['audit']
compliant: False
```

Now add `"write"` to `granted` and predict the new output before running again.
