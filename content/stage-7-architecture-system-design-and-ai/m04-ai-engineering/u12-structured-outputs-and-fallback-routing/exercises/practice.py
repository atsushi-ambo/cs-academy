def extract_json_object(raw_text):
    raise NotImplementedError


def backoff_delay(attempt, base_delay=0.5, max_delay=8.0):
    raise NotImplementedError


def route_with_fallback(prompt, providers, max_retries=1):
    raise NotImplementedError
