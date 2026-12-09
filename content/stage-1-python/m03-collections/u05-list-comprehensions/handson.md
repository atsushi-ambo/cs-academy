# Hands-on: Latency Metrics Script

Time: about 20 minutes. Type every command yourself.

## Goal

Write a script that cleans raw hostnames, labels latencies, and flattens
per-region latency batches using list comprehensions.

## Step 1. Explore comprehensions in the REPL

```bash
python3
```

```python
>>> [n * 2 for n in [1, 2, 3]]
[2, 4, 6]
>>> [n for n in range(6) if n % 2 == 0]
[0, 2, 4]
>>> ["slow" if t > 500 else "ok" for t in [120, 900]]
['ok', 'slow']
>>> [n for row in [[1, 2], [3, 4]] for n in row]
[1, 2, 3, 4]
```

Type `exit()` to leave.

## Step 2. Create a project folder with Git

```bash
mkdir -p ~/cs-academy-work/s1-comprehensions
cd ~/cs-academy-work/s1-comprehensions
git init
```

## Step 3. Write `metrics.py`

Create `metrics.py`:

```python
raw_hosts = [" Web01 ", "", "  ", "DB01"]
batches = [[120, 650], [80, 950]]

hosts = [h.strip().lower() for h in raw_hosts if h.strip()]
all_ms = [ms for batch in batches for ms in batch]
labels = ["slow" if ms > 500 else "ok" for ms in all_ms]

print(f"Hosts: {hosts}")
print(f"All ms: {all_ms}")
print(f"Labels: {labels}")
```

Run it:

```bash
python3 metrics.py
```

Expected output:

```text
Hosts: ['web01', 'db01']
All ms: [120, 650, 80, 950]
Labels: ['ok', 'slow', 'ok', 'slow']
```

## Step 4. Commit your work

```bash
git add metrics.py
git commit -m "Add latency metrics script using list comprehensions"
```

## Done when

- [ ] `python3 metrics.py` prints the expected output.
- [ ] You practiced transform, filter, conditional, and flatten comprehensions in the REPL.
- [ ] The work is committed with Git.
