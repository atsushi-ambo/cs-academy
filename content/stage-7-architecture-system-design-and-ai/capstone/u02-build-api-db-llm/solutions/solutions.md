# Solutions

## `init_and_upsert_ticket`

`INSERT OR IGNORE` paired with a `PRIMARY KEY` makes ticket insertion idempotent, and `cur.rowcount == 1` distinguishes a newly inserted row from an ignored duplicate.
Excluding SQLite B-tree index lookup O(log n), the Python wrapper is O(1) time and space.

## `handle_create_ticket`

Validating the payload first avoids unnecessary DB or LLM work. Checking SQLite before calling `llm_fn` ensures duplicate retries return `200` without burning LLM tokens. Wrapping `json.loads` in `try/except` with an allowlist guarantees safe fallback to `"general"`.
Excluding DB and LLM latency, parsing and validation run in O(n) time for n response bytes.

## `evaluate_triage`

Iterating over each labeled case once computes exact-match accuracy and preserves every mismatch for prompt debugging.
For m cases, the harness overhead is O(m) time and O(m) space in the worst case.
