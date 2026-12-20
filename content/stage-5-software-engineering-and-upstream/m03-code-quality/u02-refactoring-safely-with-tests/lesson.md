# Refactoring safely with tests

## Why & mental model

A small rewrite in a paging rule can wake up the wrong engineer—or miss an outage. **Refactoring** improves internal structure *without* changing **observable behavior** (its **contract**). Write **characterization tests** first to lock down what the existing code returns—especially at boundary cutoffs—before editing anything.

## Safety loop and comparison

```text
old code ----> [ same characterization tests ] <---- refactored code
```

| Strategy | Goal | Regression risk | When to use |
| --- | --- | --- | --- |
| Unchecked rewrite | Replace code quickly | High (breaks edge cases) | Avoid without test coverage |
| Test-backed refactor | Preserve contract, clean internals | Low (tests catch drift) | Lowering **technical debt** safely |

## Worked step-by-step trace

Trace locking down a 5-minute paging cutoff before extracting helpers:

```python
def page_required(minutes, acknowledged):
    return minutes >= 5 and not acknowledged

print(page_required(4, False), page_required(5, False), page_required(5, True))
# False True False
```

1. **Pin behavior**: record `(4, False) -> False`, `(5, False) -> True`, and `(5, True) -> False` in tests on the *old* code.
2. **Make one small change**: extract a helper or simplify branching without altering any inputs/outputs.
3. **Re-run tests**: if `>= 5` accidentally becomes `> 5`, `(5, False)` immediately fails and stops the **regression**.

## Common mistakes & edge cases

- **Testing far from the edge**: checking only `minutes = 10` misses an off-by-one bug at `5`. Test `cutoff - 1`, `cutoff`, and `cutoff + 1`.
- **Changing container contracts**: returning a `set` instead of a `list` silently drops duplicates and order—keep duplicates if callers expect them.
- **Mixing refactor and feature edits**: keep behavior-preserving cleanup in its own commit so failures are unambiguous.

## Practical & interview takeaway

Technical debt slows teams down when code feels unsafe to touch. Characterization tests turn scary legacy modules into safe refactors—record edge cases, make one small structural edit, and re-run the exact suite.

## ポイント要約（日本語）

- **リファクタリング**は外から見た振る舞い（契約）を変えずに内部構造を改善する作業。
- 先に**特性テスト**で現在の境界値（例：`4`, `5`, `6`）や戻り値の重複・順序を記録してから手を入れる。
- 1回の変更を小さく保ち、毎回同じテストを再実行して回帰（デグレ）を即座に検知する。
