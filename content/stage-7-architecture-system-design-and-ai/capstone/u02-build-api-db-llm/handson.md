# Hands-on · test your API + SQLite + LLM vertical slice locally

Create a temporary working directory:

```sh
cap_dir=$(mktemp -d) && cd "$cap_dir" && pwd
```

Run a self-contained Python stdlib check that exercises SQLite persistence, idempotency, and LLM fallback:

```sh
python3 - "$cap_dir/triage.db" <<'PY'
import json, sqlite3, sys

conn = sqlite3.connect(sys.argv[1])
conn.execute(
    "CREATE TABLE IF NOT EXISTS tickets "
    "(id TEXT PRIMARY KEY, subject TEXT NOT NULL, body TEXT NOT NULL, category TEXT NOT NULL)"
)

def fake_llm(subject, body):
    return json.dumps({"category": "billing" if "invoice" in subject.lower() else "general"})

def ingest(ticket_id, subject, body):
    row = conn.execute(
        "SELECT id, subject, body, category FROM tickets WHERE id = ?", (ticket_id,)
    ).fetchone()
    if row:
        return 200, row
    cat = json.loads(fake_llm(subject, body)).get("category", "general")
    conn.execute("INSERT INTO tickets VALUES (?, ?, ?, ?)", (ticket_id, subject, body, cat))
    conn.commit()
    return 201, (ticket_id, subject, body, cat)

print("first:", ingest("t-100", "Invoice #42", "Double charge"))
print("retry:", ingest("t-100", "Invoice #42", "Double charge"))
PY
```

- [ ] Confirm the first call returns `201` with category `billing`.
- [ ] Confirm the retry returns `200` with the same stored row.
- [ ] Inspect `triage.db` with `sqlite3 "$cap_dir/triage.db" "SELECT * FROM tickets;"` and verify only one row exists.
