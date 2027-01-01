# Type hints, copying, and CLI tools with argparse

> Reference sheet. Learn step by step in `steps.yaml`.

## Aliasing, Shallow Copy, and Deep Copy

| Operation | Outer container | Nested items |
| --- | --- | --- |
| `b = a` | Shared | Shared |
| `b = copy.copy(a)` | New copy | **Shared** |
| `b = copy.deepcopy(a)` | New copy | New copy |

```text
shallow = copy.copy(orig)
orig -----> [ ref_inner ] <--- shallow   (shared!)

deep = copy.deepcopy(orig)
orig -----> [ inner_A ]
deep -----> [ inner_B ]                  (independent)
```

## Mutable Default Argument Trap

Defaults are evaluated **once** at `def` time, not per call:

```python
# Bug: every call shares one list
def add_bug(item, bucket=[]):
    bucket.append(item)
    return bucket

# Safe: use None as a sentinel
def add_item(item: str, bucket: list[str] | None = None) -> list[str]:
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket
```

## Modern Type Hints (Python 3.10+)

```python
from collections.abc import Callable

def apply_all(
    items: list[str],
    transform: Callable[[str], str],
    limit: int | None = None,
) -> dict[str, int]:
    chosen = items if limit is None else items[:limit]
    return {transform(x): len(x) for x in chosen}
```

Hints live in `__annotations__` for tools like `mypy` and are **not** enforced at runtime.

## Testable CLIs with `argparse`

Accept `argv` and pass it to `parse_args(argv)` so tests avoid patching `sys.argv`:

```python
import argparse

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser()
    p.add_argument("--host", required=True)
    p.add_argument("--port", type=int, default=443)
    p.add_argument("--verbose", action="store_true")
    return p

args = build_parser().parse_args(["--host", "api01", "--verbose"])
```

## Common Mistakes

- Using `copy.copy()` on nested configs and mutating shared inner lists/dicts.
- Writing `def fn(tags=[])` instead of `tags: list[str] | None = None`.
- Assuming type hints raise `TypeError` at runtime.

## ポイント要約（日本語）

- `copy.copy()` は外側だけ複製し入れ子は共有する。完全に独立させるには `copy.deepcopy()` を使う。
- ミュータブルなデフォルト引数（`[]` 等）は全呼び出しで共有されるため、`None` を使って関数内で初期化する。
- Python 3.10+ の型ヒント（`list[str]`, `int | None`, `Callable`）は実行時に強制されない。
- `parse_args(argv)` にリストを渡せる設計にすると、`argparse` のCLIを容易にテストできる。
