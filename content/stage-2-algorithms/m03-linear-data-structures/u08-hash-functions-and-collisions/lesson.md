# Hash functions and collisions (chaining, open addressing)

A route table maps keys to values in `O(1)` average time—even when two keys land on the same slot number.

## Mental model

A **hash function** turns a key into an integer (e.g., summing/combining `ord(ch)`), and `% capacity` picks a slot `0..capacity - 1`. When two keys collide, we resolve it via:
- **Chaining**: each bucket holds a list of `(key, value)` pairs.
- **Open addressing (linear probing)**: all pairs live in one flat table; on collision, probe `(slot + step) % capacity`.

```text
Chaining (cap = 4):               Linear probing (cap = 4, c & g start at 3):
  bucket 1: [("a", 4), ("e", 8)]    slot 0: ("g", 9)  <- wrapped!
                                    slot 3: ("c", 5)
```

| Aspect | Chaining | Linear Probing |
|---|---|---|
| Storage | Bucket array + per-bucket list | Single flat slot array |
| Delete | Remove pair from bucket | Needs tombstone (not plain `None`) |
| Trade-off | Easy deletes, extra list objects | Cache-friendly, forms **clusters** |
| Resize | Rehash when load factor `> 0.75` | Rehash while load factor `< 0.7` |

## Worked trace: Resize and rehash

Suppose chaining (`capacity = 4`) holds `("a", 4)` (`hash = 1`) and `("e", 8)` (`hash = 5`):
1. At `capacity = 4`: `1 % 4 = 1` and `5 % 4 = 1` → both collide in bucket `1`.
2. Resize to `capacity = 8` and **rehash** every saved pair with `% 8`.
3. Now `1 % 8 = 1` (`"a"` stays in bucket `1`), while `5 % 8 = 5` (`"e"` moves to bucket `5`).

## Common mistakes & edge cases

- **Skipping rehash on resize**: copying old buckets directly leaves keys in wrong slots for `% new_cap`.
- **Unbounded probing on a full ring**: a full table has no `None` to stop the loop—always bound probes to `capacity` steps.
- **Duplicate keys on update**: overwrite an existing key's value rather than appending a second pair.

## Interview pattern takeaway

Understanding load factor, clustering, tombstones, and rehashing is essential for **Design HashMap / HashSet** and explains why worst-case hash lookup is `O(n)`.

## Model answer

The slot index is a remainder that uses capacity. A larger capacity can give a different slot for the same key. I rehash each key so a later lookup can find it.

## ポイント要約（日本語）

- `hash % capacity` で格納位置を決めるため、異なるキーが同じスロットに衝突します。
- **チェイン法**はバケット内のリストに複数ペアを保持し、**線形探索法**は空スロットを隣から順に探します（満杯時は探索回数を `capacity` で打ち切ります）。
- 負荷率の上昇でリサイズするときは、新しい `capacity` で全キーを再計算（**rehash**）して再配置します。
