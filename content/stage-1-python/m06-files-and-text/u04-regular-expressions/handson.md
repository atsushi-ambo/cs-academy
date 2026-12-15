# Hands-on: Redact Secrets and Extract IPs from a Log

Time: about 20 minutes. Type every command yourself to build muscle memory.

## Goal

Write a small regex script that masks sensitive API tokens in server logs and
lists the IPv4 addresses found in the traffic.

## Step 1. Create a project folder with Git

```bash
mkdir -p ~/cs-academy-work/s1-regex
cd ~/cs-academy-work/s1-regex
git init
```

## Step 2. Write `scrub_log.py`

```python
import re

raw_log = """
client=10.0.1.24 GET /api/items HTTP/1.1 token=sk_live_99a1
client=192.168.0.5 POST /login HTTP/1.1 token=tok-xyz-42
"""

scrubbed = re.sub(r"token=[A-Za-z0-9_-]+", "token=[REDACTED]", raw_log.strip())
ips = re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", scrubbed)

print(scrubbed)
print("IPs:", ips)
```

Run it:

```bash
python3 scrub_log.py
```

Expected output:

```text
client=10.0.1.24 GET /api/items HTTP/1.1 token=[REDACTED]
client=192.168.0.5 POST /login HTTP/1.1 token=[REDACTED]
IPs: ['10.0.1.24', '192.168.0.5']
```

## Step 3. Commit your work

```bash
git add scrub_log.py
git commit -m "Add regex log scrubber and IP extractor"
```

## Done when

- [ ] `python3 scrub_log.py` prints the redacted lines and extracted IP list.
- [ ] Both tokens are replaced with `token=[REDACTED]`.
- [ ] The work is committed with Git.
