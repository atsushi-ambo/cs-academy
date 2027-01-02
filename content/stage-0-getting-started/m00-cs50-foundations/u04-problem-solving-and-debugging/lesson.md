# Think Like a Programmer: Pseudocode, Decomposition, and Debugging

## The 4-step problem-solving method

Facing a blank editor can feel intimidating. Professional programmers shrink that blank page into four steady steps before worrying about syntax:

```text
  [1. Understand & Edge Cases]
               |
               v
  [2. Write Pseudocode]
               |
               v
  [3. Decompose into Small Parts]
               |
               v
  [4. Verify & Debug]  ---> (repeat if a test fails)
```

- **Understand & edge cases**: Read the task carefully. Ask what happens for empty lists, zero, negative numbers, or reversed boundaries (like `start > stop`).
- **Pseudocode**: Outline the steps in plain human language. It does not need valid Python syntax.
- **Decompose**: Break a large task into tiny, self-contained ideas (for example, checking length first, then checking letters and digits separately).
- **Verify & debug**: Test with normal *and* boundary inputs. When something disagrees, inspect step by step instead of guessing.

## Correctness vs Design vs Style

Working code is a great first milestone — and engineers also care about how cleanly it is built:

| Lens | Core question | Good example | Warning sign |
| --- | --- | --- | --- |
| **Correctness** | Does it produce the right answer for every input? | Returns `0` when `start > stop` | Fails on empty input or off-by-one boundary |
| **Design** | Is it structured simply without surprises? | Builds a new `cleaned` list | Mutates the caller's list with `.remove()` |
| **Style** | Is it pleasant for a human to read? | Clear names (`has_digit`, `total`) | Cryptic names (`x1`, `tmp2`) and messy spacing |

## Rubber-duck debugging & print/trace debugging

When a **bug** appears, don't randomly rearrange lines hoping the tests turn green.

1. **Rubber-duck debugging**: Explain your function out loud, line by line, as if teaching a rubber duck on your desk. Say what each variable holds and why each `if` runs. The moment your spoken logic disagrees with the code on screen, you have found the bug!
2. **Print / trace debugging**: Insert a temporary `print(...)` inside a loop (or use CS Academy's `🔍 Trace` button) to watch actual values change step by step. Remove temporary debug prints once the bug is fixed.

## Four classic beginner bugs

Almost every beginner trips over the same four bugs — spotting them quickly is a superpower:

| Classic bug | What goes wrong | Fix |
| --- | --- | --- |
| **Off-by-one `range`** | `range(start, stop)` stops *before* `stop` | Use `range(start, stop + 1)` when `stop` is included |
| **Missing `return`** | Function computes a value locally and returns `None` | Add `return result` explicitly |
| **Mutating caller's list** | Calling `.remove()` / `.append()` alters the caller's data (and `.remove()` during a loop skips items!) | Build and return a **new** list |
| **Wrong indentation** | `return` sits inside the `for` loop, exiting on item #1 | Unindent `return` to align with `for` |

## Worked step-by-step trace

Look at this buggy function that wants to sum `1` through `3` inclusive:

```python
def buggy_sum(start, stop):
    total = 0
    for n in range(start, stop):  # Bug: stops before stop!
        total += n
        return total              # Bug: indented inside the loop!
```

When called with `buggy_sum(1, 3)`:
1. `total = 0`
2. Loop enters with `n = 1`.
3. `total` becomes `1`.
4. `return total` immediately exits with `1` instead of `6`!

Fixing **both** bugs (use `stop + 1` and unindent `return total`) gives:

| Iteration | `n` | `total` after `total += n` |
| --- | --- | --- |
| 1 | `1` | `1` |
| 2 | `2` | `3` |
| 3 | `3` | `6` |

After the loop finishes, `return total` returns `6`.

## Common mistakes & edge cases

- **Forgetting `start > stop`**: In `sum_inclusive(5, 3)`, `range(5, 4)` produces nothing, returning `0` — an explicit check makes that contract obvious.
- **Confusing `0` with invalid**: In `clean_positive_scores`, the rule `0 <= s <= 100` *includes* both `0` and `100`!
- **Assuming non-letters are digits**: Symbols like `!` or `_` return `False` for both `ch.isalpha()` and `ch.isdigit()`.
- **Testing only the happy path**: Always try an empty list, a boundary value, and a mixed input.

## ポイント要約（日本語）

- コードを書く前に **「①理解・境界ケース → ②擬似コード → ③分解 → ④検証・デバッグ」** の4ステップを踏むと迷いにくい。
- コードの良さは **Correctness（正しさ）・Design（設計）・Style（読みやすさ）** の3つの視点で見る。
- バグが出たら**ラバーダック・デバッグ**（声に出して1行ずつ説明）や **`print()` / トレース**で「予想」と「現実」がズレた行を特定する。
- 初心者がよく出会う4大バグは **① `range` の1つズレ ② `return` 忘れ（`None`） ③ 呼び出し元のリスト変更 ④ インデント位置のミス**。
