# Hands-on: Server Inventory Counter

Time: about 20 minutes. Type every command yourself.

## Goal

Write a script that counts servers by role and groups hostnames by role using
dictionaries.

## Step 1. Explore dictionaries in the REPL

```bash
python3
```

```python
>>> ports = {"http": 80, "https": 443}
>>> ports.get("ssh", 22)
22
>>> "http" in ports
True
>>> 80 in ports
False
>>> list(ports.items())
[('http', 80), ('https', 443)]
```

Type `exit()` to leave.

## Step 2. Create a project folder with Git

```bash
mkdir -p ~/cs-academy-work/s1-dicts
cd ~/cs-academy-work/s1-dicts
git init
```

## Step 3. Write `inventory.py`

Create `inventory.py`:

```python
servers = [
    ("web01", "web"),
    ("db01", "db"),
    ("web02", "web"),
    ("cache01", "cache"),
]

counts = {}
groups = {}
for host, role in servers:
    counts[role] = counts.get(role, 0) + 1
    if role not in groups:
        groups[role] = []
    groups[role].append(host)

for role, total in counts.items():
    print(f"{role}: {total} -> {groups[role]}")
```

Run it:

```bash
python3 inventory.py
```

Expected output:

```text
web: 2 -> ['web01', 'web02']
db: 1 -> ['db01']
cache: 1 -> ['cache01']
```

## Step 4. Commit your work

```bash
git add inventory.py
git commit -m "Add server inventory counter using dicts"
```

## Done when

- [ ] `python3 inventory.py` prints the expected output.
- [ ] You verified `key in d` vs `value in d` in the REPL.
- [ ] The work is committed with Git.
