# Caching with a hash table: memo and LRU cache

A cache reuses earlier work—such as a line count for a log segment—instead of recomputing it.

## Mental model

- **Memoization** stores function results by input key in a `dict` for `O(1)` reuse.
- An **LRU (Least Recently Used) cache** caps size at `capacity`, ordering entries by **recency** and evicting the oldest unused item when full. Pairing a `dict` (`key -> node`) with a **doubly linked list** gives `O(1)` `get` and `put` (also built into `collections.OrderedDict` and `@functools.lru_cache`).

```text
LRU (capacity = 2):
  dict:  "db" -> node db,  "api" -> node api
  chain: oldest [db] <-> [api] newest
```

| Strategy | Eviction | `get` / `put` | Python built-in |
|---|---|---|---|
| Memoization | Unbounded (never evicts) | `O(1)` | `@functools.cache` |
| Bounded LRU | Evicts oldest unused | `O(1)` | `@functools.lru_cache(maxsize=k)` |
| `OrderedDict` LRU | `move_to_end` + `popitem(last=False)` | `O(1)` | `collections.OrderedDict` |

## Worked trace: `capacity = 2` LRU sequence

1. `put("db", 10)`, `put("api", 20)` → order: `[db, api]` (`db` oldest).
2. `get("db")` → **hit** (`10`), move `db` to newest → `[api, db]`.
3. `put("web", 30)` → full! Evict `"api"`, delete from `dict`, insert `"web"` → `[db, web]`.
4. `get("api")` → **miss**.

## Common mistakes & edge cases

- **Treating `0` or `None` as a miss**: a saved `0`, `False`, or `None` is a valid hit. Test `if key in cache:`, not `if cache.get(key):`.
- **Updating an existing key**: `put` on an existing key must promote it to newest *without* evicting another key.
- **Stale data**: invalidate or version keys when underlying source data changes.

## Interview pattern takeaway

**LRU Cache** (`dict + doubly linked list`) is a classic interview design: neither structure alone gives `O(1)` lookup plus `O(1)` recency reordering.

## Model answer

The dict finds the node for a given key. On a cache hit, I move that node to the newest end. The oldest end gives me the next key to evict.

## ポイント要約（日本語）

- **メモ化**は入力をキーに結果を `dict` へ保存して再計算を防ぎます。
- **LRUキャッシュ**はハッシュ表（`O(1)` 検索）と双方向連結リスト（`O(1)` 移動・追い出し）を組み合わせ、容量上限内で最も古く使われていない項目を追い出します（`OrderedDict` や `@lru_cache` も有効）。
- 保存値が `0` や `None` でもヒットになるため、判定は `key in cache` で行い、既存キー更新時も最新端へ移します。
