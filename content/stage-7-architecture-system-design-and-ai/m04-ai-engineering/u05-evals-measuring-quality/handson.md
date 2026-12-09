# Hands-on · diff two prompt versions on a golden set

This is optional. Run the snippet below with `python3` to simulate grading two prompt versions
and printing a compact regression report.

```sh
python3 - <<'PY'
golden = [
    {"id": "refund-1", "expected": "5 business days"},
    {"id": "hours-1", "expected": "9am"},
    {"id": "cancel-1", "expected": "no fee"},
]
v1_outputs = {
    "refund-1": "Refunds arrive in 5 business days.",
    "hours-1": "We open at 9am daily.",
    "cancel-1": "Please contact support.",
}
v2_outputs = {
    "refund-1": "Refunds take about a week.",
    "hours-1": "Open from 9am.",
    "cancel-1": "Cancellations have no fee.",
}

v1 = {c["id"]: c["expected"].lower() in v1_outputs[c["id"]].lower() for c in golden}
v2 = {c["id"]: c["expected"].lower() in v2_outputs[c["id"]].lower() for c in golden}
regs = sorted(k for k in v1 if v1[k] and not v2[k])
imps = sorted(k for k in v1 if not v1[k] and v2[k])
print({"v1_pass": sum(v1.values()), "v2_pass": sum(v2.values()), "regressions": regs, "improvements": imps})
PY
```

Notice that both versions pass 2 of 3 cases, yet `refund-1` regressed while `cancel-1` improved.

- [ ] Run the script and verify `regressions` is `['refund-1']`.
- [ ] Update `v2_outputs["refund-1"]` to include `"5 business days"` and re-run.
- [ ] Confirm `regressions` becomes `[]` and `v2_pass` rises to `3`.
