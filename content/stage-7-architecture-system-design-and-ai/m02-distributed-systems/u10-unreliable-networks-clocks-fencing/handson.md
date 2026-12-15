# Hands-on · test fencing tokens and HLC updates

This is optional. Run a small Python script in your terminal to verify how fencing tokens reject stale writes and how HLC preserves causality.

```sh
python3 - <<'EOF'
state = {"data": {}, "max_token": 0}

def fenced_write(key, val, token):
    if token <= state["max_token"]:
        return False
    state["data"][key] = val
    state["max_token"] = token
    return True

print("leader 2 (token 34):", fenced_write("doc", "v2", 34))
print("zombie 1 (token 33):", fenced_write("doc", "v1-stale", 33))
print("final storage:", state)
EOF
```

Expect:

```text
leader 2 (token 34): True
zombie 1 (token 33): False
final storage: {'data': {'doc': 'v2'}, 'max_token': 34}
```

- [ ] Run the script and verify `zombie 1 (token 33)` is rejected.
- [ ] Re-run with token `34` sent a second time and verify duplicates are also rejected.
- [ ] Check `time.monotonic()` in Python's REPL and compare it with `time.time()`.
