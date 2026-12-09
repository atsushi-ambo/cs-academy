# Hands-on: Endpoint Directory

Time: about 20 minutes. Type every command yourself to build muscle memory.

## Goal

Write a small script that stores server endpoints as tuples, unpacks them into a
lookup table keyed by `(host, port)`, and prints a clean summary.

## Step 1. Explore tuples in the Python REPL

Start Python:

```bash
python3
```

Try these lines one by one:

```python
>>> a = ("web01")
>>> type(a)
<class 'str'>
>>> b = ("web01",)
>>> type(b)
<class 'tuple'>
>>> host, port = ("db01", 5432)
>>> host, port
('db01', 5432)
>>> first, *rest = [10, 20, 30]
>>> first, rest
(10, [20, 30])
```

Type `exit()` to leave the REPL.

## Step 2. Create a project folder with Git

```bash
mkdir -p ~/cs-academy-work/s1-tuples
cd ~/cs-academy-work/s1-tuples
git init
```

## Step 3. Write `endpoints.py`

Create `endpoints.py`:

```python
records = [
    ("web01", 80, "http"),
    ("web01", 443, "https"),
    ("db01", 5432, "postgres"),
]

port_map = {}
for host, port, service in records:
    port_map[(host, port)] = service

print(f"Total endpoints: {len(port_map)}")
print(f"web01:443 -> {port_map[('web01', 443)]}")
```

Run it:

```bash
python3 endpoints.py
```

Expected output:

```text
Total endpoints: 3
web01:443 -> https
```

## Step 4. Commit your work

```bash
git add endpoints.py
git commit -m "Add endpoint directory using tuples"
```

## Done when

- [ ] `python3 endpoints.py` prints the expected output.
- [ ] You tested `(x,)` vs `(x)` in the REPL.
- [ ] The work is committed with Git.
