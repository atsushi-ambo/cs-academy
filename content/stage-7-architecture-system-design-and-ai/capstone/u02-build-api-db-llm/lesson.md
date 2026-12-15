# Build: API + database + LLM feature

## Why this matters

An AI feature is only production-ready when its boring engineering boundaries are solid: input validation, parameterized SQL, idempotent retries, strict output parsing, and offline evaluations.

## Architecture of the vertical slice

```text
POST /tickets -> validate payload -> check SQLite by id
                                        |-- exists -> 200 stored record (skip LLM)
                                        +-- new    -> call LLM -> validate JSON/allowlist
                                                      -> fallback "general" -> INSERT -> 201
```

## Key engineering practices

- **Parameterized SQL**: Always pass values as `?` parameters to `sqlite3`.
- **Idempotency**: Check for an existing primary key before invoking the LLM so client retries do not double-bill or create duplicate rows.
- **Deterministic fallback**: Treat LLM output as untrusted data. Catch `json.JSONDecodeError`, verify types, and restrict categories to an allowlist.
- **Offline evals**: Run a labeled dataset through your classifier on every prompt or model change to catch accuracy regressions early.

## Summary

Keep the LLM behind a strict schema boundary, protect storage with idempotency, and gate prompt changes with offline evals.

### Model answer

Before calling the LLM, the handler looks up the ticket ID in SQLite using a parameterized query. If the ID already exists, it returns HTTP 200 with the stored record so retries never duplicate rows or waste LLM tokens. For new tickets, the handler parses the LLM response inside a try/except block and checks the category against a strict allowlist. If the JSON is malformed or the category is unknown, it falls back deterministically to "general" and still persists the ticket safely.
