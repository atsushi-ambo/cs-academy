# Clean code: names and functions

## Why & mental model

A worker and its audit report can disagree if each encodes its own retry rule. Clean code prevents drift using **role-and-unit names** and **separation of concerns** (splitting pure decisions from formatting and I/O **side effects**). Three principles guide structure: **DRY** (one source of truth for one rule), **KISS** (simple logic), and **YAGNI** (skip unused features).

## Pipeline and comparison

```text
job facts ---> [ should_retry() ] ---> [ retry_label() ] ---> [ write_report_row() ]
                pure decision (bool)    text label (str)       side effect (I/O)
```

| Aspect | Error-prone code | Clean code |
| --- | --- | --- |
| Variable name | `time = 30` (seconds or minutes?) | `timeout_sec = 30` |
| Shared rule | Copied in worker & report | One `should_retry(attempts, cap)` |
| Function focus | Decides, formats, and prints together | Pure decision + labeler + writer |
| Unused options | Speculative `fast_mode=False` flag | Built only when needed (YAGNI) |

## Worked step-by-step trace

Trace separating decision and label for `attempts = 3`, `cap = 3`:

```python
def should_retry(attempts, cap):
    return attempts < cap

def retry_label(can_retry):
    return "retry" if can_retry else "stop"

can_retry = should_retry(3, 3)  # False (3 < 3 is False)
print(retry_label(can_retry))   # "stop"
```

1. `should_retry(3, 3)` is a **pure function**: no I/O, trivial to unit-test at `cap = 3`.
2. `retry_label(False)` maps the boolean to `"stop"` without duplicating `< cap`.
3. Both workers and audit reports call `should_retry`, keeping behavior and logs aligned.

## Common mistakes & edge cases

- **Unitless names**: `time` or `size` hides units (`sec` vs `ms`, `bytes` vs `KB`). Put the unit in the name.
- **Wrong DRY**: merge duplicate copies of *one* rule, but keep *unrelated* rules separate so changing one does not break the other.
- **Unclear booleans**: prefer predicate names (`can_retry`, `is_ready`) over ambiguous nouns (`retry`).

## Practical & interview takeaway

Pure, single-responsibility functions with explicit units read like documentation and test without mocks. In interviews, separating pure logic from printing/I/O immediately shows clean engineering judgment.

## ポイント要約（日本語）

- 変数名には役割と**単位**（`timeout_sec` 等）を入れ、真偽値は `can_retry` のように明確にする。
- 判断（純粋関数）・文字列化・出力（副作用）を分ける**関心の分離**で保守性を高める。
- 同一ルールは **DRY** で共通化し、不要な機能は **YAGNI** で作らない（別ルールは無理に混ぜない）。
