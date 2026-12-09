# Hands-on: Server Inventory Diff

Time: about 20 minutes. Type every command yourself.

## Goal

Write a script that compares expected servers against running servers using set
operations to report missing, extra, and healthy hosts.

## Step 1. Explore sets in the REPL

```bash
python3
```

```python
>>> type({})
<class 'dict'>
>>> type(set())
<class 'set'>
>>> {"a", "b"} | {"b", "c"}
{'a', 'b', 'c'}
>>> {"a", "b"} - {"b", "c"}
{'a'}
```

Type `exit()` to leave.

## Step 2. Create a project folder with Git

```bash
mkdir -p ~/cs-academy-work/s1-sets
cd ~/cs-academy-work/s1-sets
git init
```

## Step 3. Write `diff_hosts.py`

Create `diff_hosts.py`:

```python
expected = {"web01", "web02", "db01"}
running = {"web01", "db01", "cache01"}

print(f"Healthy: {sorted(expected & running)}")
print(f"Missing: {sorted(expected - running)}")
print(f"Extra:   {sorted(running - expected)}")
```

Run it:

```bash
python3 diff_hosts.py
```

Expected output:

```text
Healthy: ['db01', 'web01']
Missing: ['web02']
Extra:   ['cache01']
```

## Step 4. Commit your work

```bash
git add diff_hosts.py
git commit -m "Add server inventory diff using sets"
```

## Done when

- [ ] `python3 diff_hosts.py` prints the expected output.
- [ ] You tested `type({})` vs `type(set())` in the REPL.
- [ ] The work is committed with Git.
