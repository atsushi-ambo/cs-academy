# Hands-on · parse a synthetic SSE stream in your terminal

This is optional. Use `python3` in any scratch directory to inspect how an SSE stream turns into
plain text without needing an API key.

```sh
python3 - <<'PY'
import json

stream = [
    ": keep-alive",
    'data: {"delta": "Tokens "}',
    "",
    'data: {"delta": "arrive "}',
    'data: {"delta": "fast."}',
    "data: [DONE]",
    'data: {"delta": "never-shown"}',
]

out = []
for line in stream:
    if not line.startswith("data: "):
        continue
    payload = line[6:].strip()
    if payload == "[DONE]":
        break
    out.append(json.loads(payload).get("delta", ""))

print("".join(out))
PY
```

Expect `Tokens arrive fast.`. Try removing the `if payload == "[DONE]": break` check and notice
how `json.loads("[DONE]")` immediately fails with `JSONDecodeError`.

- [ ] Run the snippet and verify the output is `Tokens arrive fast.`.
- [ ] Confirm that `: keep-alive` and blank lines are skipped cleanly.
- [ ] Test adding a tool schema dict and printing it with `json.dumps(..., indent=2)`.
