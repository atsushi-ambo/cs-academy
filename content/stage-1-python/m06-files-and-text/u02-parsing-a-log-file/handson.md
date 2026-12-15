# Hands-on: Summarize a Server Log File

Time: about 20 minutes. Type every command yourself to build muscle memory.

## Goal

Create a sample server log file and write a Python script that parses it line
by line, skips malformed lines, and prints a severity summary.

## Step 1. Create a project folder with Git

```bash
mkdir -p ~/cs-academy-work/s1-log-parser
cd ~/cs-academy-work/s1-log-parser
git init
```

## Step 2. Create `sample.log`

```bash
cat <<'EOF' > sample.log
# server log
[INFO] web01: started on 0.0.0.0:443
[WARN] web01: slow query 820ms
[ERROR] db01: connection lost at 10:15:00

corrupted line
[ERROR] api01: upstream timeout
EOF
```

## Step 3. Write `log_summary.py`

```python
from pathlib import Path

counts = {}
with Path("sample.log").open("r", encoding="utf-8") as handle:
    for raw in handle:
        line = raw.strip()
        if not line or line.startswith("#") or not line.startswith("["):
            continue
        tag, sep, rest = line.partition(" ")
        if not sep or not tag.endswith("]"):
            continue
        host, colon, msg = rest.partition(":")
        if not colon or not host.strip() or not msg.strip():
            continue
        level = tag[1:-1].upper()
        counts[level] = counts.get(level, 0) + 1

for level in sorted(counts):
    print(f"{level}: {counts[level]}")
```

Run it:

```bash
python3 log_summary.py
```

Expected output:

```text
ERROR: 2
INFO: 1
WARN: 1
```

## Step 4. Commit your work

```bash
git add sample.log log_summary.py
git commit -m "Add server log summary parser"
```

## Done when

- [ ] `python3 log_summary.py` prints `ERROR: 2`, `INFO: 1`, `WARN: 1`.
- [ ] Blank, comment, and corrupted lines are skipped without crashing.
- [ ] The work is committed with Git.
