# Hands-on · draft and lint a 1-page English design doc

Create a scratch directory so your draft stays outside the repo:

```sh
cap_dir=$(mktemp -d) && cd "$cap_dir" && pwd
```

Write a concise `design-doc.md` for your Support Ticket Triage Service:

```sh
cat <<'EOF' > "$cap_dir/design-doc.md"
# Design Doc: Support Ticket Triage Service

## Context
Support engineers manually tag 10,000 incoming tickets per day.

## Goals
- Ingest tickets via an idempotent HTTP API and store them in SQLite.
- Classify tickets with an LLM and fall back to "general" on invalid output.

## Non-Goals
- Multi-region failover
- Custom model fine-tuning

## SLO
- 99.9% monthly availability (43.2 min error budget)
- p95 latency <= 800 ms

## Trade-offs (ADR-001)
- Chose SQLite over managed Postgres for v1 simplicity; revisit above 50 writes/sec.
EOF
```

Verify that all required headings are present:

```sh
python3 - "$cap_dir/design-doc.md" <<'PY'
import sys
text = open(sys.argv[1]).read()
required = ["## Context", "## Goals", "## Non-Goals", "## SLO", "## Trade-offs"]
missing = [h for h in required if h not in text]
print("OK" if not missing else f"MISSING: {missing}")
PY
```

- [ ] Confirm the script prints `OK`.
- [ ] Add one capacity calculation (peak QPS and monthly token cost) to `design-doc.md`.
- [ ] Read your Trade-offs section aloud in English in under 45 seconds.
