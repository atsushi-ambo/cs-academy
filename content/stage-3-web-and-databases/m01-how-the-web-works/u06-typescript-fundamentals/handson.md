# Hands-on: Runtime Schema & Union Validator

Time: about 20 minutes. Type every command yourself.

## Goal

Build a small Python script that simulates TypeScript's structural checks,
discriminated union validation, and utility type transforms on JSON-like dicts.
(If you also have Node/TypeScript installed locally, you can optionally check the
equivalent `.ts` snippet with `tsc --noEmit`.)

## Step 1. Explore exact runtime type checks in Python

```bash
python3
```

```python
>>> isinstance(True, int)
True
>>> type(True) is int
False
>>> type(42) is int
True
>>> {"id", "kind"} <= {"id", "kind", "extra"}
True
```

Type `exit()` to leave.

## Step 2. Create a workspace folder

```bash
mkdir -p ~/cs-academy-work/s3-ts-models
cd ~/cs-academy-work/s3-ts-models
git init
```

## Step 3. Write `ts_check.py`

Create `ts_check.py`:

```python
def matches(value, expected):
    if expected == "bool":
        return isinstance(value, bool)
    if expected == "int":
        return type(value) is int
    if expected == "str":
        return isinstance(value, str)
    return False

variants = {
    "ok": {"body": "str"},
    "err": {"code": "int"},
}

events = [
    {"kind": "ok", "body": "created"},
    {"kind": "err", "code": 503},
    {"kind": "err", "code": True},
    {"kind": "timeout"},
]

for ev in events:
    tag = ev.get("kind")
    if tag not in variants:
        print(f"REJECT unknown tag: {tag}")
        continue
    schema = variants[tag]
    bad = [k for k, t in schema.items() if k not in ev or not matches(ev[k], t)]
    if bad:
        print(f"REJECT {tag}: bad fields {bad}")
    else:
        print(f"ACCEPT {tag}: {ev}")
```

Run it:

```bash
python3 ts_check.py
```

Expected output:

```text
ACCEPT ok: {'kind': 'ok', 'body': 'created'}
ACCEPT err: {'kind': 'err', 'code': 503}
REJECT err: bad fields ['code']
REJECT unknown tag: timeout
```

## Step 4. Commit your work

```bash
git add ts_check.py
git commit -m "Add runtime validator modeling TypeScript unions"
```

## セルフチェック（日本語）

- [ ] `python3 ts_check.py` が上の4行と同じ結果を出力することを確認した。
- [ ] Pythonでは `isinstance(True, int)` が `True` になるため、`bool` と `int` を区別する必要がある理由を説明できる。
- [ ] TypeScriptの型注釈はコンパイル後に消去される（型消去）ため、外部APIレスポンスに実行時チェックが必要な理由を説明できる。
- [ ] Gitコミットが完了している。
