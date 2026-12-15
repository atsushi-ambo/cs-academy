# Hands-on: Build a Two-Module Package

Time: about 20 minutes. Type every command yourself to build muscle memory.

## Goal

Create a small Python package `netops` with two modules, run it with
`python3 -m`, and verify that importing a module does not trigger its
`__main__` block.

## Step 1. Create the package directory with Git

```bash
mkdir -p ~/cs-academy-work/s1-packages/netops
cd ~/cs-academy-work/s1-packages
git init
```

## Step 2. Create package files

Create `netops/__init__.py` (empty file):

```bash
touch netops/__init__.py
```

Create `netops/formatters.py`:

```python
def endpoint(host, port=443):
    return f"{host}:{port}"


if __name__ == "__main__":
    print("Direct run:", endpoint("localhost", 8080))
```

Create `netops/cli.py`:

```python
from netops.formatters import endpoint


def main():
    print("Primary:", endpoint("api01"))
    print("Database:", endpoint("db01", 5432))


if __name__ == "__main__":
    main()
```

## Step 3. Run the package module

```bash
python3 -m netops.cli
```

Expected output:

```text
Primary: api01:443
Database: db01:5432
```

Notice `"Direct run: ..."` was **not** printed when `netops.cli` imported
`netops.formatters`.

## Step 4. Commit your work

```bash
git add netops
git commit -m "Create netops package with formatters and cli modules"
```

## Done when

- [ ] `python3 -m netops.cli` prints `Primary: api01:443` and `Database: db01:5432`.
- [ ] `python3 -m netops.formatters` prints `Direct run: localhost:8080`.
- [ ] The work is committed with Git.
