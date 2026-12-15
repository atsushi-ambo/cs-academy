# Hands-on · verify RBAC, audit hash chains, and SLOs in your terminal

This is optional. Run the snippet below with `python3` to test tenant isolation, build a 2-entry
hash-chained audit log, tamper with entry 0, and watch verification catch it.

```sh
python3 - <<'PY'
import hashlib, json, math

def append_entry(log, entry):
    prev = "GENESIS" if not log else log[-1]["hash"]
    payload = json.dumps(entry, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256((prev + payload).encode("utf-8")).hexdigest()
    log.append({"entry": dict(entry), "prev_hash": prev, "hash": digest})

def verify(log):
    prev = "GENESIS"
    for rec in log:
        payload = json.dumps(rec["entry"], sort_keys=True, separators=(",", ":"))
        expected = hashlib.sha256((prev + payload).encode("utf-8")).hexdigest()
        if rec["prev_hash"] != prev or rec["hash"] != expected:
            return False
        prev = rec["hash"]
    return True

log = []
append_entry(log, {"tenant": "acme", "actor": "u1", "action": "read", "allowed": True})
append_entry(log, {"tenant": "acme", "actor": "u2", "action": "delete", "allowed": False})
print("Valid before tamper:", verify(log))
log[0]["entry"]["action"] = "delete"
print("Valid after tamper :", verify(log))

latencies = [120, 150, 210, 340, 480, 510, 620, 790, 880, 1150]
p95 = sorted(latencies)[math.ceil(0.95 * len(latencies)) - 1]
print("p95 latency (ms)   :", p95)
PY
```

Expect `Valid before tamper: True`, `Valid after tamper : False`, and `p95 latency (ms)   : 1150`.

- [ ] Run the script and verify tampering flips `verify(log)` from `True` to `False`.
- [ ] Try deleting `log[0]` instead of editing it and confirm `verify(log)` still returns `False`.
- [ ] Change `1150` to `920` and confirm p95 drops below a `1000ms` SLO limit.
