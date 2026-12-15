# Hands-on · test structured parsing and fallback routing in your terminal

This is optional. Run the snippet below with `python3` to watch a router retry a flaky primary
provider, fall back to a secondary provider, and parse a fenced JSON response.

```sh
python3 - <<'PY'
import json

calls = {"primary": 0}

def primary(prompt):
    calls["primary"] += 1
    raise TimeoutError("primary timed out")

def secondary(prompt):
    return '```json\n{"route": "billing", "confidence": 0.92}\n```'

providers = [{"name": "primary", "call": primary}, {"name": "secondary", "call": secondary}]
trace = []
result = None
for p in providers:
    for _ in range(2):
        try:
            raw = p["call"]("Refund invoice #9")
            cleaned = raw.strip().removeprefix("```json").removesuffix("```").strip()
            result = json.loads(cleaned)
            trace.append((p["name"], "ok"))
            break
        except (TimeoutError, ValueError) as exc:
            trace.append((p["name"], type(exc).__name__))
    if result is not None:
        break

print("Result:", result)
print("Trace :", trace)
PY
```

Expect `primary` to record two `TimeoutError` entries and `secondary` to succeed with
`{'route': 'billing', 'confidence': 0.92}`.

- [ ] Run the script and verify `Trace` shows both primary attempts before secondary succeeds.
- [ ] Change `primary` to raise `PermissionError` and add a fail-fast branch.
- [ ] Make `secondary` return invalid JSON once, then valid JSON on attempt 2.
