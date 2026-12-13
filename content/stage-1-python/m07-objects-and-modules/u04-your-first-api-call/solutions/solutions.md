# Solutions and Explanations

## 1. `build_chat_request`

```python
def build_chat_request(model, system_prompt, user_prompt, temperature=0.2):
    model = model.strip()
    user_prompt = user_prompt.strip()
    if not model:
        raise ValueError("model must not be empty")
    if not user_prompt:
        raise ValueError("user_prompt must not be empty")
    messages = []
    if system_prompt and system_prompt.strip():
        messages.append({"role": "system", "content": system_prompt.strip()})
    messages.append({"role": "user", "content": user_prompt})
    return {
        "model": model,
        "temperature": temperature,
        "messages": messages,
    }
```

- Validating `model` and `user_prompt` up front catches bad inputs before
  making a network call.
- Omitting an empty `system_prompt` keeps the `messages` list clean.

## 2. `build_auth_headers`

```python
def build_auth_headers(api_key):
    key = api_key.strip() if isinstance(api_key, str) else ""
    if not key:
        raise ValueError("api_key must not be empty")
    return {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }
```

- Failing fast on an empty API key avoids sending unauthenticated requests and
  getting confusing `401` errors later.

## 3. `parse_chat_response`

```python
def parse_chat_response(status_code, raw_body):
    import json

    if status_code != 200:
        raise RuntimeError(f"API error {status_code}")
    try:
        data = json.loads(raw_body)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError("Invalid JSON response") from exc
    if not isinstance(data, dict):
        raise ValueError("Response must be a JSON object")
    choices = data.get("choices")
    if not isinstance(choices, list) or not choices:
        raise ValueError("Missing choices in response")
    message = choices[0].get("message") if isinstance(choices[0], dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str):
        raise ValueError("Missing text content in response")
    usage = data.get("usage")
    total_tokens = usage.get("total_tokens", 0) if isinstance(usage, dict) else 0
    return {"text": content, "total_tokens": total_tokens}
```

- Checking `status_code != 200` first separates HTTP errors from JSON parsing
  errors, and defensive dictionary checks turn malformed responses into clear
  `ValueError` exceptions.
