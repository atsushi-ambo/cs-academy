# Solutions and Explanations

## 1. `extract_ipv4s`

```python
def extract_ipv4s(text):
    import re

    candidates = re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", text)
    valid = []
    for ip in candidates:
        octets = [int(part) for part in ip.split(".")]
        if all(0 <= num <= 255 for num in octets):
            valid.append(ip)
    return valid
```

- Using a simple regex to find 4 dot-separated 1–3 digit groups and then
  checking `0 <= num <= 255` in Python is much easier to read and maintain than
  encoding numeric ranges inside a complex regex.

## 2. `redact_tokens`

```python
def redact_tokens(text):
    import re

    return re.sub(r"token=[A-Za-z0-9_-]+", "token=[REDACTED]", text)
```

- `re.sub` replaces every match of `token=<value>` in a single pass while
  leaving the rest of the log line intact.

## 3. `parse_request_line`

```python
def parse_request_line(line):
    import re

    match = re.fullmatch(r"([A-Z]+) (/\S*) HTTP/(\d+\.\d+)", line.strip())
    return match.groups() if match else None
```

- `re.fullmatch` ensures no extra trailing characters slip past validation, and
  `match.groups()` returns the 3 captured strings as a tuple.
