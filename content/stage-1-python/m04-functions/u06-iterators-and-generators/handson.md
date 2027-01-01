# Hands-on: Streaming Log Filter in Constant Memory

Time: about 20 minutes. Type every command yourself.

## Goal

Build a lazy generator pipeline that reads simulated log lines, filters errors, and pulls only the first 2 matches with `itertools.islice`.

## Step 1. Explore `iter`, `next`, and `yield` in the REPL

```bash
python3
```

```python
>>> it = iter(["alpha", "beta"])
>>> next(it)
'alpha'
>>> next(it)
'beta'
>>> next(it, "done")
'done'
>>> g = (n * 10 for n in range(1, 4))
>>> list(g)
[10, 20, 30]
>>> list(g)
[]
```

Type `exit()` to leave.

## Step 2. Create a working folder

```bash
mkdir -p ~/cs-academy-work/s1-generators
cd ~/cs-academy-work/s1-generators
git init
```

## Step 3. Write `stream_logs.py`

Create `stream_logs.py`:

```python
from itertools import islice


def read_lines():
    sample = [
        " INFO boot ok \n",
        " ERROR disk full \n",
        " INFO health ok \n",
        " ERROR timeout \n",
        " ERROR unreachable \n",
    ]
    for row in sample:
        yield row


def error_lines(lines):
    cleaned = (line.strip() for line in lines)
    return (line for line in cleaned if line.startswith("ERROR"))


first_two = list(islice(error_lines(read_lines()), 2))
print("First two errors:", first_two)
```

Run it:

```bash
python3 stream_logs.py
```

Expected output:

```text
First two errors: ['ERROR disk full', 'ERROR timeout']
```

## Step 4. Commit your work

```bash
git add stream_logs.py
git commit -m "Add lazy log streaming pipeline with generators and islice"
```

## セルフチェック（日本語）

- [ ] `python3 stream_logs.py` が最初の2件のエラーだけを表示した。
- [ ] REPL で同じジェネレータに `list(g)` を2回呼ぶと2回目が `[]` になることを確認した。
- [ ] `read_lines()` から `ERROR unreachable` まで進まずに処理が止まる理由を説明できる。
- [ ] `stream_logs.py` を Git にコミットした。
