# Your first API call (HTTP + JSON, an LLM API)

> Reference sheet. In the app you learn this unit step by step (`steps.yaml`).
> Use this page to review everything on one page.

## Four parts of an HTTP JSON API call

1. **Method & URL**: e.g., `POST https://api.example.com/v1/chat/completions`
2. **Headers**: `Content-Type: application/json` and `Authorization: Bearer <key>`
3. **Request body**: Python dict serialized to UTF-8 JSON (`json.dumps(payload).encode("utf-8")`)
4. **Response**: HTTP **status code** (`200`, `401`, `429`, `500`, ...) + JSON body

## Building an LLM chat request

```python
payload = {
    "model": "demo-llm",
    "temperature": 0.2,
    "messages": [
        {"role": "system", "content": "Be concise."},
        {"role": "user", "content": "Explain HTTP 429 in one sentence."},
    ],
}
```

## Sending with the standard library (`urllib.request`)

```python
import json
import os
from urllib.request import Request, urlopen

api_key = os.environ["LLM_API_KEY"]
req = Request(
    "https://api.example.com/v1/chat/completions",
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    },
    method="POST",
)
# with urlopen(req, timeout=15) as resp:
#     data = json.loads(resp.read().decode("utf-8"))
```

## Parsing responses and handling errors safely

- Always check `status_code == 200` before indexing into `choices[0]`.
- Handle `401` (bad/missing key), `429` (rate limit), and `5xx` (server error).
- Use `.get("usage", {}).get("total_tokens", 0)` for optional fields.
- Test request builders and response parsers **offline** with mock JSON so unit
  tests are fast, deterministic, and free.

## Summary

- Keep API keys in environment variables, never in Git.
- Serialize requests with `json.dumps`, send `Content-Type: application/json`
  and `Authorization: Bearer ...`.
- Validate status codes and JSON structure before reading nested fields.
