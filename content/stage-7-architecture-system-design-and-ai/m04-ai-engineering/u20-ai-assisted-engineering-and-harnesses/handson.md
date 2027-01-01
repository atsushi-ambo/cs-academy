# Hands-on: Simulate a coding agent harness

Time: about 20 minutes. Run every experiment in pure Python 3.

## Goal

Build and probe three harness primitives in the terminal: priority-based context packing, resolved-path tool gating, and ordered verification + diff auditing.

## Step 1. Context budget packer

```sh
python3 - <<'PY'
items = [
    {"id": "raw_log", "tokens": 80, "priority": 1, "pinned": False},
    {"id": "agents_md", "tokens": 25, "priority": 10, "pinned": True},
    {"id": "failing_test", "tokens": 40, "priority": 8, "pinned": False},
    {"id": "diff_stat", "tokens": 20, "priority": 5, "pinned": False},
]
budget = 100
ordered = sorted(items, key=lambda x: (not x["pinned"], -x["priority"], x["id"]))
kept, dropped, used = [], [], 0
for item in ordered:
    if used + item["tokens"] <= budget:
        kept.append(item["id"])
        used += item["tokens"]
    else:
        dropped.append(item["id"])
print(f"kept={kept} dropped={dropped} used={used}/{budget}")
PY
```

Expected output:

```text
kept=['agents_md', 'failing_test', 'diff_stat'] dropped=['raw_log'] used=85/100
```

Lower `budget` to `65` and confirm `diff_stat` drops while `agents_md` and `failing_test` remain.

## Step 2. Workspace path boundary check

```sh
python3 - <<'PY'
from pathlib import Path

base = Path("/tmp/demo-repo").resolve()
for raw in ("src/app.py", "../demo-repo-evil/x.py", "../../etc/passwd"):
    target = (base / raw).resolve()
    inside = target.is_relative_to(base)
    naive = str(target).startswith(str(base))
    print(f"{raw:24} is_relative_to={inside!s:5} startswith={naive!s:5}")
PY
```

Notice how `startswith` is fooled by `../demo-repo-evil/x.py`, whereas `is_relative_to` rejects it cleanly.

## Step 3. Audit a sample agent diff

```sh
python3 - <<'PY'
diff = """--- a/runner.py
+++ b/runner.py
-assert result == 42
+subprocess.run(cmd, shell=True)
"""
added = [line for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++")]
removed = [line for line in diff.splitlines() if line.startswith("-") and not line.startswith("---")]
print("unsafe_shell:", any("shell=True" in line for line in added))
print("assertion_dropped:", any("assert " in line for line in removed) and not any("assert " in line for line in added))
PY
```

Expected output:

```text
unsafe_shell: True
assertion_dropped: True
```

## セルフチェック（日本語）

- [ ] トークン予算を `65` に下げても `agents_md` と `failing_test` が優先して残ることを確認した。
- [ ] `../demo-repo-evil/x.py` で `startswith` が誤判定し、`is_relative_to` が正しく拒否することを確かめた。
- [ ] 差分監査スクリプトが `shell=True` 追加と `assert` 削除を両方検出できた。
