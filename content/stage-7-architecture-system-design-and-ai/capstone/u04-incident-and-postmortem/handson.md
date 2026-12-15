# Hands-on · triage a simulated outage log and write a postmortem

Create a scratch directory:

```sh
cap_dir=$(mktemp -d) && cd "$cap_dir" && pwd
```

Generate a small JSONL request log and compute the blast radius:

```sh
python3 - "$cap_dir/requests.jsonl" <<'PY'
import json, sys
from collections import Counter

sample = [
    {"endpoint": "/tickets", "status": 201, "tenant": "acme"},
    {"endpoint": "/tickets", "status": 500, "tenant": "acme"},
    {"endpoint": "/tickets", "status": 503, "tenant": "globex"},
    {"endpoint": "/healthz", "status": 200, "tenant": "internal"},
]
with open(sys.argv[1], "w") as f:
    for row in sample:
        f.write(json.dumps(row) + "\n")

errs = [r for r in sample if r["status"] >= 500]
tenants = sorted({r["tenant"] for r in errs})
top_ep = Counter(r["endpoint"] for r in errs).most_common(1)[0][0]
print(f"errors={len(errs)}/{len(sample)} tenants={tenants} top={top_ep}")
PY
```

- [ ] Confirm the script prints `errors=2/4 tenants=['acme', 'globex'] top=/tickets`.
- [ ] Draft a 10-line `postmortem.md` in `$cap_dir` containing Summary, Impact, Timeline, Blameless Root Cause, and one P0 Action Item with owner and due date.
- [ ] Check that your root cause names a missing system guardrail rather than a person.
