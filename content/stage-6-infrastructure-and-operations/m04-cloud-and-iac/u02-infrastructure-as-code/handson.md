# Simulate an IaC plan and drift check locally

These optional commands run in your own terminal using Python. They are not graded.

## 1. Run a quick state diff in Python

```sh
python3 -c '
current = {"vpc": {"cidr": "10.0.0.0/16"}, "web": {"count": 2}}
desired = {"vpc": {"cidr": "10.0.0.0/16"}, "web": {"count": 3}, "db": {"engine": "pg"}}
for rid in sorted(set(current) | set(desired)):
    if rid not in current:
        print("+", rid, "create")
    elif rid not in desired:
        print("-", rid, "delete")
    elif current[rid] != desired[rid]:
        print("~", rid, "update")
    else:
        print("=", rid, "noop")
'
```

## 2. Check idempotency

Re-run the same comparison after setting `current = desired`. Every line should print `= <id> noop`.

## Check your notes
- Explain why reviewing a `plan` before `apply` is critical when `- delete` appears.
- Describe how manual console changes cause configuration drift.
