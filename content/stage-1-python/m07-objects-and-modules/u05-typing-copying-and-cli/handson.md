# Hands-on: Typed CLI Config Inspector

Time: about 20 minutes. Type every command yourself.

## Goal

Experiment with shallow vs deep copy, mutable defaults, modern type hints, and a testable `argparse` CLI script.

## Step 1. Observe copying and defaults in the REPL

```bash
python3
```

```python
>>> import copy
>>> orig = {"tags": ["prod"]}
>>> shallow = copy.copy(orig)
>>> deep = copy.deepcopy(orig)
>>> shallow["tags"].append("eu")
>>> orig["tags"], deep["tags"]
(['prod', 'eu'], ['prod'])
>>> def bad(x, acc=[]):
...     acc.append(x)
...     return acc
...
>>> bad(1), bad(2)
([1, 2], [1, 2])
```

Type `exit()` to leave.

## Step 2. Create a working folder

```bash
mkdir -p ~/cs-academy-work/s1-typing-cli
cd ~/cs-academy-work/s1-typing-cli
git init
```

## Step 3. Write `inspect_cli.py`

Create `inspect_cli.py`:

```python
import argparse
from collections.abc import Callable


def format_target(
    host: str,
    port: int,
    transform: Callable[[str], str],
    tag: str | None = None,
) -> str:
    label = f"{transform(host)}:{port}"
    return f"{label} [{tag}]" if tag is not None else label


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Inspect a target endpoint")
    parser.add_argument("--host", required=True)
    parser.add_argument("--port", type=int, default=443)
    parser.add_argument("--tag", default=None)
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    print(format_target(args.host, args.port, str.lower, args.tag))


if __name__ == "__main__":
    main()
```

Run it:

```bash
python3 inspect_cli.py --host API01 --port 8443 --tag prod
```

Expected output:

```text
api01:8443 [prod]
```

## Step 4. Commit your work

```bash
git add inspect_cli.py
git commit -m "Add typed endpoint inspector CLI using argparse"
```

## セルフチェック（日本語）

- [ ] `python3 inspect_cli.py --host API01 --port 8443 --tag prod` が `api01:8443 [prod]` を出力した。
- [ ] REPL で `copy.copy` が内側のリストを共有し、`copy.deepcopy` が独立していることを確認した。
- [ ] REPL で `bad(1), bad(2)` が両方 `[1, 2]` になる理由を説明できる。
- [ ] `inspect_cli.py` を Git にコミットした。
