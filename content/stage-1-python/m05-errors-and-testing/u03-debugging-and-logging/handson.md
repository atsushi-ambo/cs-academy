# Hands-on: Debug and Add Logging to a Worker Script

Time: about 20 minutes. Type every command yourself to build muscle memory.

## Goal

Step through a small script with `breakpoint()` (`pdb`), then replace debug
`print()` statements with `logging`.

## Step 1. Create a project folder with Git

```bash
mkdir -p ~/cs-academy-work/s1-debugging
cd ~/cs-academy-work/s1-debugging
git init
```

## Step 2. Try `pdb` interactively

Create `worker.py`:

```python
import logging

logging.basicConfig(level=logging.WARNING, format="%(levelname)s:%(message)s")
logger = logging.getLogger("worker")


def check_latencies(samples, limit_ms=300):
    slow = []
    for host, ms in samples:
        logger.debug("checking %s (%dms)", host, ms)
        if ms >= limit_ms:
            logger.warning("slow host %s: %dms", host, ms)
            slow.append(host)
    return slow


if __name__ == "__main__":
    data = [("web01", 120), ("web02", 450), ("db01", 300)]
    slow_hosts = check_latencies(data)
    logger.error("slow count=%d", len(slow_hosts))
```

Run it:

```bash
python3 worker.py
```

Expected output:

```text
WARNING:slow host web02: 450ms
WARNING:slow host db01: 300ms
ERROR:slow count=2
```

## Step 3. Try stepping with `pdb`

Run Python under `pdb` from the command line without editing the file:

```bash
python3 -m pdb worker.py
```

Type `n` a few times, `p data` when in `__main__`, and `q` to quit.

## Step 4. Commit your work

```bash
git add worker.py
git commit -m "Add latency worker with logging"
```

## Done when

- [ ] `python3 worker.py` prints the expected `WARNING` and `ERROR` lines.
- [ ] You stepped through `worker.py` with `python3 -m pdb worker.py`.
- [ ] The work is committed with Git.
