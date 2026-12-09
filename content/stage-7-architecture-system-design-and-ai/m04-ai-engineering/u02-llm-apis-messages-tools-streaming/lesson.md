# LLM APIs: messages, tools, streaming

## Why this matters

Every LLM feature rests on three HTTP-level building blocks: sending structured message arrays,
declaring callable tools cleanly, and streaming partial responses so users see text right away.

## Message roles and context budgets

```text
[system] -> [user] -> [assistant] -> [tool] -> [assistant]
   ^                                              ^
   keep rules                               keep newest turns
```

Because chat APIs are stateless, your app resends history on every call. When history grows past
your token budget, keep the leading `system` prompt and retain the newest contiguous turns that fit.

## Example

```python
import json

lines = [": ping", 'data: {"delta": "Hello "}', 'data: {"delta": "world"}', "data: [DONE]"]
pieces = []
for line in lines:
    if not line.startswith("data: "):
        continue
    payload = line[6:].strip()
    if payload == "[DONE]":
        break
    pieces.append(json.loads(payload).get("delta", ""))
print("".join(pieces))
```

This prints `Hello world`. Comment lines are ignored, and `[DONE]` stops the loop cleanly.

## Common mistakes

- Dropping the `system` prompt during truncation, which makes the model forget its instructions.
- Listing a parameter in `required` without defining it in `properties`.
- Passing blank lines or `: keep-alive` SSE comments directly into `json.loads`.

## At work

Production API wrappers isolate message trimming, schema validation, and SSE parsing into pure
functions with unit tests so you can test edge cases without paying for live API calls.

## Summary

Tag every turn with the right role, trim old turns without losing the system prompt, validate tool
schemas before sending them, and parse only `data: ` lines up to `[DONE]`.

### Model answer

Keeping the system message ensures the model still follows its core rules even when older user and
assistant turns are trimmed to fit the token budget. In SSE streaming, `[DONE]` is the end-of-stream
sentinel that tells the client to stop parsing further data chunks.
