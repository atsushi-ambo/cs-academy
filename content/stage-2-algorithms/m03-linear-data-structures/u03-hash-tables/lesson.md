# Hash tables

A hash table lets a log tool find or count a service by name in `O(1)` average time without scanning every entry.

## Mental model

A **hash function** turns a **hashable** key (such as a `str`, `int`, or `tuple` of immutables) into a slot index inside an array of buckets. Because two keys can land on the same slot (a **collision**), Python checks key equality after reaching the slot. Use a `set` when you only need membership (`seen`), and a `dict` when each key maps to a value (counts, grouped lists, or saved positions).

```text
key "api" ──> hash("api") ──> slot index ──> compare key == "api" ──> ("api", 503)
```

| Task | Structure | Key pattern | Average time per item |
|---|---|---|---|
| Deduplicate / membership | `set` | `if x in seen:` | `O(1)` |
| Frequency count | `dict` | `counts[k] = counts.get(k, 0) + 1` | `O(1)` |
| Group items | `dict` of `list` | `groups.setdefault(k, []).append(v)` | `O(1)` |
| One-pass Two Sum | `dict` | Check `target - x in pos` before `pos[x] = i` | `O(1)` |

## Worked trace: One-pass Two Sum

Given `nums = [2, 7, 11, 15]` and `target = 9`:

1. `i = 0, x = 2`: `complement = 9 - 2 = 7`. Is `7` in `pos` (`{}`)? No. Save `pos[2] = 0`.
2. `i = 1, x = 7`: `complement = 9 - 7 = 2`. Is `2` in `pos` (`{2: 0}`)? Yes! Return `(pos[2], 1) = (0, 1)`.

Looking up `complement` *before* storing `pos[x] = i` guarantees an element never pairs with itself (for example, `x = 4` with `target = 8` when `4` appears only once).

## Common mistakes & edge cases

- **Truthiness vs. membership**: `if counts.get(k):` treats a stored value of `0` or `None` as missing. Always test `if k in counts:`.
- **Unhashable keys**: `list`, `dict`, and `set` cannot be keys or `set` elements (`TypeError: unhashable type`). Convert a list to `tuple(items)` when grouping by contents (or `tuple(sorted(s))` for anagrams).
- **Pre-populating Two Sum**: inserting all indices first can cause `x` to match its own index unless you check `pos[comp] != i`. One-pass lookup avoids that bug cleanly.

## Interview pattern takeaway

Whenever a problem asks "have I seen the partner/complement before?", "count frequencies", or "group by signature" (Two Sum, Group Anagrams, Contains Duplicate), a hash table upgrades an `O(n^2)` nested search into a single `O(n)` pass.

## Model answer

The dict stores the first position of each earlier value. I look up the complement before saving the current value. That way an item can never match itself.

## ポイント要約（日本語）

- ハッシュ表（`dict` / `set`）はキーのハッシュ値から格納位置を直接計算し、平均 `O(1)` で検索・登録できます。
- 値が `0` や `None` のキーを欠損と誤認しないよう、存在確認は必ず `key in d` を使います。
- **Two Sum（1パス）**では `d[x] = i` を保存する*前に* `target - x in d` を調べることで、同じ要素を2回使うバグを防ぎます。
