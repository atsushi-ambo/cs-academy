"""Exercises for "Your first API call (HTTP + JSON, an LLM API)".

Replace each `raise NotImplementedError` with your solution.
"""


def build_chat_request(model, system_prompt, user_prompt, temperature=0.2):
    """Build a JSON-ready dict for an LLM chat-completions API call.

    Strip `model` and `user_prompt`; raise ValueError if either is empty.
    Include a 'system' message only if `system_prompt` (stripped) is non-empty,
    followed by the 'user' message.

    >>> build_chat_request("demo-llm", "Be brief.", "Hi")
    {'model': 'demo-llm', 'temperature': 0.2, 'messages': [{'role': 'system', 'content': 'Be brief.'}, {'role': 'user', 'content': 'Hi'}]}
    """
    raise NotImplementedError


def build_auth_headers(api_key):
    """Return HTTP headers for a JSON Bearer-token API call.

    Strip whitespace from `api_key` and raise ValueError if it is empty.

    >>> build_auth_headers("sk-123")
    {'Authorization': 'Bearer sk-123', 'Content-Type': 'application/json'}
    """
    raise NotImplementedError


def parse_chat_response(status_code, raw_body):
    """Parse a mock HTTP status code and JSON body from a chat-completions API.

    - If `status_code != 200`, raise RuntimeError(f"API error {status_code}").
    - Parse `raw_body` as JSON; raise ValueError on invalid JSON or if
      choices[0]['message']['content'] is missing or not a string.
    - Return {'text': <content>, 'total_tokens': <int, default 0>}.

    >>> parse_chat_response(200, '{"choices":[{"message":{"content":"ok"}}],"usage":{"total_tokens":12}}')
    {'text': 'ok', 'total_tokens': 12}
    """
    raise NotImplementedError
