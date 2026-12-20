# Loop patterns: counting, accumulating, searching, nested loops

## Why & mental model

Most loops compose four standard templates: **counting** matches, **accumulating** values, **searching** for the first match, and **nested traversal** across rows. Knowing the template tells you what to initialize before the loop, what to update inside it, and what to return after it.

## Pattern comparison

| Pattern | Initial state | Inside loop | Stop rule | After loop |
| --- | --- | --- | --- | --- |
| Count | `count = 0` | `if match: count += 1` | End of sequence | Return `count` |
| Accumulate | `total = 0` | `if match: total += val` | End of sequence | Return `total` |
| Search | (none) | `if match: return item` | **First** match | Return sentinel (`-1` / `None`) |
| Filter | `kept = []` | `if match: kept.append(x)` | End of sequence | Return `kept` |

## Worked step-by-step trace

1. **Sum matches** on `[2, 12, 18]` (`size >= 10`): `2` skipped (`total=0`), `12` added (`12`), `18` added (`30`).
2. **Nested loops** on `[[4, 7], [], [9]]`: outer row 0 visits `4, 7`; row 1 (`[]`) runs inner loop 0 times; row 2 visits `9`.
3. **Why in-place `remove()` skips elements** on `nums = [2, 4, 6]`:

```text
step 1: iterator at index 0 -> sees 2 -> removes 2 -> list becomes [4, 6]
step 2: iterator moves to index 1 -> sees 6 (SKIPPED 4 now at index 0!)
```

Build a fresh list (`kept.append(x)`) instead of mutating while iterating.

## Common mistakes & edge cases

- **Early "not found" return inside the loop**: putting `else: return -1` inside `for` aborts on the very first non-matching item! Always put the missing sentinel *after* the loop.
- **Empty lists or empty inner rows**: `[]` or `[[]]` must work without special crashes (`count=0`, `total=0`, search returns sentinel).
- **Mutating a list in place**: `remove()` or `pop()` shifts remaining indexes left and skips neighbors.

## Practical & interview takeaway

Picking the right template prevents premature-return and list-mutation bugs in log filters and data pipelines. In interviews, nested loops over `R` rows of length `C` take **O(R × C)** time—always check empty inner rows and early exits.

## ポイント要約（日本語）

- ループは **Count（件数）**・**Accumulate（合計）**・**Search（最初の1件で終了）**・**Filter（新リストへ抽出）** の4型で考える。
- 探索の「見つからない」戻り値は `if/else` の中ではなく**ループの後**に置く。
- ループ中の `remove()` は添字がずれて隣を飛ばすため、新しいリストへ `append()` する。
