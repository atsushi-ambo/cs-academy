# Hands-on: Log Summary and Rolling Window CLI

Time: about 20 minutes. Type every command yourself.

## Goal

Use `enumerate`, `zip`, `any`, `all`, `sorted(key=...)`, `Counter`, `defaultdict`, and `deque` to summarize service checks.

## Step 1. Try built-in helpers in the REPL

```bash
python3
```

```python
>>> list(enumerate(["backup", "verify"], start=1))
[(1, 'backup'), (2, 'verify')]
>>> list(zip(["web01", "api01", "db01"], [200, 503]))
[('web01', 200), ('api01', 503)]
>>> any([False, False, True]), all([True, True, False])
(True, False)
>>> all([])
True
```

Type `exit()` to leave.

## Step 2. Create a working folder

```bash
mkdir -p ~/cs-academy-work/s1-collections-stdlib
cd ~/cs-academy-work/s1-collections-stdlib
git init
```

## Step 3. Write `summary.py`

Create `summary.py`:

```python
from collections import Counter, defaultdict, deque

tags = ["auth", "db", "auth", "api", "db", "auth"]
counts = Counter(tags)
print("Top 2:", counts.most_common(2))

pairs = [("api01", "prod"), ("db01", "prod"), ("api02", "staging")]
by_env = defaultdict(list)
for host, env in pairs:
    by_env[env].append(host)
print("By env:", dict(by_env))

recent = deque(maxlen=3)
for event in ["boot", "sync", "health", "alert"]:
    recent.append(event)
print("Recent:", list(recent))
```

Run it:

```bash
python3 summary.py
```

Expected output:

```text
Top 2: [('auth', 3), ('db', 2)]
By env: {'prod': ['api01', 'db01'], 'staging': ['api02']}
Recent: ['sync', 'health', 'alert']
```

## Step 4. Commit your work

```bash
git add summary.py
git commit -m "Add service summary script using collections module"
```

## セルフチェック（日本語）

- [ ] `python3 summary.py` が期待どおりの3行を出力した。
- [ ] REPL で `zip` が短い方のリストで止まることを確認した。
- [ ] `deque(maxlen=3)` に4件追加すると最初の要素 `"boot"` が押し出されることを確認した。
- [ ] `summary.py` を Git にコミットした。
