# Hands-on: Offline LLM API Client Prototype

Time: about 20 minutes. Type every command yourself to build muscle memory.

## Goal

Write a small Python script that builds a real `urllib.request.Request` for an
LLM chat-completions endpoint, verifies the headers and JSON bytes, and parses a
mock JSON response—completely offline with zero API cost.

## Step 1. Create a project folder with Git

```bash
mkdir -p ~/cs-academy-work/s1-api-call
cd ~/cs-academy-work/s1-api-call
git init
```

## Step 2. Write `llm_client.py`

```python
import json
import os
from urllib.request import Request


def build_request(url, api_key, model, prompt):
    payload = {
        "model": model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": "Be concise."},
            {"role": "user", "content": prompt},
        ],
    }
    return Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )


def parse_response(status_code, raw_json):
    if status_code != 200:
        raise RuntimeError(f"API error {status_code}")
    data = json.loads(raw_json)
    text = data["choices"][0]["message"]["content"]
    tokens = data.get("usage", {}).get("total_tokens", 0)
    return text, tokens


if __name__ == "__main__":
    api_key = os.environ.get("LLM_API_KEY", "demo-key")
    req = build_request(
        "https://api.example.com/v1/chat/completions",
        api_key,
        "demo-llm",
        "What is HTTP 429?",
    )
    mock_body = json.dumps(
        {
            "choices": [
                {
                    "message": {
                        "role": "assistant",
                        "content": "HTTP 429 means Too Many Requests.",
                    }
                }
            ],
            "usage": {"total_tokens": 24},
        }
    )
    reply, tokens = parse_response(200, mock_body)
    print(f"Prepared {req.get_method()} ({len(req.data)} bytes)")
    print(f"Reply: {reply} ({tokens} tokens)")
```

Run it:

```bash
python3 llm_client.py
```

Expected output:

```text
Prepared POST (143 bytes)
Reply: HTTP 429 means Too Many Requests. (24 tokens)
```

## Step 3. Commit your work

```bash
git add llm_client.py
git commit -m "Add offline LLM API request builder and response parser"
```

## Done when

- [ ] `python3 llm_client.py` prints the prepared POST request and parsed mock reply.
- [ ] No real API key is hardcoded in `llm_client.py`.
- [ ] The work is committed with Git.
