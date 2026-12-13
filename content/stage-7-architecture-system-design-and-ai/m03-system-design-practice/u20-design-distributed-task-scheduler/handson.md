# Hands-on · simulate worker lease expiry and exponential backoff

This is optional. Run Python 3 in your terminal to inspect lease reclamation and capped exponential backoff schedule steps.

```sh
python3 -c '
task = {"id": "invoice-job", "status": "running", "owner": "worker-1", "lease_until": 100}
now_ts = 105
if task["status"] == "running" and task["lease_until"] <= now_ts:
    task["owner"] = "worker-2"
    task["lease_until"] = now_ts + 30
    print("Reclaimed:", task)

base, cap = 5, 60
for attempt in range(1, 7):
    delay = min(cap, base * (2 ** (attempt - 1)))
    print(f"attempt={attempt} -> retry_in={delay}s")
'
```

Expect `Reclaimed: {'id': 'invoice-job', 'status': 'running', 'owner': 'worker-2', 'lease_until': 135}` followed by retry delays `5s, 10s, 20s, 40s, 60s, 60s`.

- [ ] Run the snippet and observe how `worker-2` cleanly reclaims the task once `now_ts >= lease_until`.
- [ ] Notice attempts 5 and 6 both cap at `60s` instead of growing to `80s` and `160s`.
