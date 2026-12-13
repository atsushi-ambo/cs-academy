# Hands-on: Service Config Builder

Time: about 20 minutes. Type every command yourself to build muscle memory.

## Goal

Write a small Python script that builds server endpoint URLs and merges default
service configurations using default arguments, keyword arguments, and
`**kwargs`.

## Step 1. Test mutable defaults in the REPL

```bash
python3
```

```python
>>> def bad(x, items=[]):
...     items.append(x)
...     return items
...
>>> bad("web01")
['web01']
>>> bad("web02")
['web01', 'web02']
```

Type `exit()` to leave the REPL.

## Step 2. Create a project folder with Git

```bash
mkdir -p ~/cs-academy-work/s1-default-args
cd ~/cs-academy-work/s1-default-args
git init
```

## Step 3. Write `config_builder.py`

```python
def build_url(host, port=443, scheme="https", path="/"):
    if not path.startswith("/"):
        path = "/" + path
    return f"{scheme}://{host}:{port}{path}"


def merge_config(base, **overrides):
    merged = dict(base)
    merged.update(overrides)
    return merged


defaults = {"timeout": 5, "retries": 3, "tls": True}
prod_cfg = merge_config(defaults, timeout=10, env="prod")

print(build_url("api.internal", path="health"))
print(prod_cfg["timeout"], prod_cfg["retries"], prod_cfg["env"])
```

Run it:

```bash
python3 config_builder.py
```

Expected output:

```text
https://api.internal:443/health
10 3 prod
```

## Step 4. Commit your work

```bash
git add config_builder.py
git commit -m "Add service config builder using default and keyword args"
```

## Done when

- [ ] `python3 config_builder.py` prints the expected output.
- [ ] You observed the mutable default trap in the REPL.
- [ ] The work is committed with Git.
