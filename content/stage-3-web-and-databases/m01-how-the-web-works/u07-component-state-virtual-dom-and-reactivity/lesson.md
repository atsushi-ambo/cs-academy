# Modern Frontend Architecture: Component State, Virtual DOM Diffing, and Reactivity

When a user types into a search box or toggles a filter, modern web apps feel instant even with thousands of elements on screen. That smoothness comes from two core architectures documented across React and MDN Web Docs: **Virtual DOM reconciliation** (minimizing expensive browser **DOM mutations**) and **reactive dependency graphs** (updating derived state cleanly with zero glitches).

## 1. Component State, Virtual DOM, and Patches

Every real browser element lives inside the **DOM** (Document Object Model), which is backed by layout and painting engines. Tearing down and recreating real DOM trees on every click wastes CPU and wipes out ephemeral UI state (cursor position, focus, open menus).

Instead, frameworks store **component state** in plain memory and render a lightweight tree description called a **Virtual DOM**:

```text
  [ State change ] ---> [ Render new VDOM ] ---> [ Diff vs old VDOM ] ---> [ Apply minimal patch ]
                                                                                  |
                                                                                  v
                                                                             [ Real DOM ]
```

When comparing a single `old_node` against `new_node` (each `None` or `{"tag": str, "props": dict, "text": str}`), **diffing** returns one of five **patch** shapes:

| Condition | Returned patch |
| --- | --- |
| Both `old_node` and `new_node` are `None` | `{"type": "NONE"}` |
| `old_node is None` and `new_node` exists | `{"type": "CREATE", "node": new_node}` |
| `old_node` exists and `new_node is None` | `{"type": "REMOVE"}` |
| `old_node.get("tag") != new_node.get("tag")` | `{"type": "REPLACE", "node": new_node}` |
| Same tag, props or text differ | `{"type": "UPDATE", "props": props_diff, "text_changed": text_changed}` |
| Same tag, no prop diff and no text change | `{"type": "NONE"}` |

### Prop Diff Rules

For same-tag updates, we want the smallest `props_diff`:
- **Added key** (in `new_props`, not in `old_props`) -> `props_diff[k] = new_props[k]`
- **Changed key** (`old_props[k] != new_props[k]`) -> `props_diff[k] = new_props[k]`
- **Removed key** (in `old_props`, not in `new_props`) -> `props_diff[k] = None` (instructing the DOM layer to remove the attribute)
- **Unchanged key** -> omitted

Text defaults to `""` via `node.get("text", "")`. That means `{"tag": "h1"}` and `{"tag": "h1", "text": ""}` are treated as equal text (`text_changed = False`).

## 2. Keyed List Reconciliation

Think about rendering a list of chat messages or editable form rows:

```text
  Old keys (by index):  [0: "a",  1: "b",  2: "c"]
  New keys (prepended): [0: "z",  1: "a",  2: "b",  3: "c"]
```

If a framework matches children only by index:
- Index 0 transforms `"a"` into `"z"` (wrongly reusing `"a"`'s input box!).
- Index 1 transforms `"b"` into `"a"`.
- Index 2 transforms `"c"` into `"b"`.
- Index 3 creates `"c"` from scratch.

A **keyed list** solves this by tracking each item with a unique identity key during **reconciliation**:
- `added`: keys in `new_keys` that are not in `old_keys` (in **`new_keys` order**)
- `removed`: keys in `old_keys` that are not in `new_keys` (in **`old_keys` order**)
- `reused`: keys in both `old_keys` and `new_keys` (in **`new_keys` order**)

Using Python sets gives `O(n + m)` time:

```python
old_set = set(old_keys)
new_set = set(new_keys)
added = [k for k in new_keys if k not in old_set]
removed = [k for k in old_keys if k not in new_set]
reused = [k for k in new_keys if k in old_set]
```

Now `"z"` is created fresh, and `"a"`, `"b"`, `"c"` keep their exact DOM nodes and **component state**!

## 3. Reactive Graphs and Glitch-Free Topological Ordering

Virtual DOM diffing minimizes *DOM writes*; **reactive graphs** minimize *state recalculations*. A **signal** holds source data (like `price`). A **computed value** derives from signals or other computed values (like `subtotal`, `tax`, and `total`).

Consider the classic **diamond graph**:

```text
               [ price ]  (signal)
                /     \
               v       v
        [ subtotal ]  [ tax ]   (computed)
               \       /
                v     v
               [ total ]        (computed)
```

Suppose `price` changes. A naive recursive DFS update can trigger a **glitch**:
1. `price` updates `subtotal`.
2. `subtotal` immediately updates `total`—combining the **new `subtotal`** with the **old stale `tax`**!
3. Only afterward does `tax` update and trigger `total` a second time.

Even if the final number settles correctly, any UI observer or side effect sees an inconsistent intermediate state (a glitch) and pays for wasted double work.

### Kahn's Algorithm with `heapq` for Deterministic Ordering

A **glitch-free update** guarantees two properties:
1. Every affected node runs **after** all of its affected upstream dependencies (**topological order**).
2. Every affected node runs **at most once** per flush.

Algorithm steps:
1. **Collect reachable subgraph**: BFS from the unique dirty roots in `changed`. Ignore unreachable nodes (including unreachable cycles!).
2. **Deduplicate edges**: Store `graph[u] = set(dependents.get(u, ()))` so duplicate edges never double-count `indegree`.
3. **Compute `indegree`** strictly inside `reachable`.
4. **Run Kahn's algorithm with a min-heap (`heapq`)**: Push all nodes with `indegree == 0`. Repeatedly pop the lexicographically smallest node `u`, append it to `order`, and decrement `indegree[v]` for each `v in graph[u]`, pushing `v` once its `indegree` hits `0`.
5. **Detect cycles**: If `len(order) != len(reachable)`, a cycle exists inside the reachable subgraph—raise `ValueError`.

## 4. Worked Trace: Diamond + Tie-Breaking

Given `dependents = {"price": ["tax", "subtotal"], "subtotal": ["total"], "tax": ["total"], "total": []}` and `changed = ["price"]`:

| Step | Ready heap (min-first) | Popped | Updated indegrees | `order` |
| --- | --- | --- | --- | --- |
| Init | `["price"]` | — | `subtotal: 1, tax: 1, total: 2` | `[]` |
| 1 | `["price"]` | `"price"` | `subtotal: 0, tax: 0, total: 2` | `["price"]` |
| 2 | `["subtotal", "tax"]` | `"subtotal"` | `tax: 0, total: 1` | `["price", "subtotal"]` |
| 3 | `["tax"]` | `"tax"` | `total: 0` | `["price", "subtotal", "tax"]` |
| 4 | `["total"]` | `"total"` | — | `["price", "subtotal", "tax", "total"]` |

`"total"` waits until both `"subtotal"` and `"tax"` finish, and `"subtotal"` always precedes `"tax"` lexicographically thanks to `heapq`.

## 5. Common Mistakes to Watch Out For

1. **Forgetting removed props**: Iterating only over `new_props` misses keys that were deleted from `old_props` and leaves stale attributes in the real DOM.
2. **Emitting `UPDATE` on no-ops**: When `props_diff` is empty and `text_changed` is `False`, return `{"type": "NONE"}`.
3. **Wrong order in `reconcile_keyed_list`**: `added` and `reused` follow `new_keys` order; `removed` follows `old_keys` order.
4. **Counting duplicate edges in `indegree`**: Always deduplicate `dependents.get(u, ())` with a `set` so `indegree` increments and decrements match 1-to-1.
5. **Rejecting unreachable cycles**: Only check cycles within the subgraph reachable from `changed`.

## ポイント要約（日本語）

- **仮想DOMとパッチ**：状態変化のたびに実DOMを丸ごと作り直すのではなく、メモリ上の軽量ツリー（Virtual DOM）同士を差分比較（diffing）し、`CREATE`・`REMOVE`・`REPLACE`・`UPDATE`・`NONE` の最小パッチだけを生成する。
- **属性差分とテキスト差分**：同じタグなら追加・変更された属性を新しい値で、削除された属性を `None` で記録する。差分が空かつ `text_changed` が `False` なら `NONE` を返す。
- **キー付きリストのリコンシリエーション**：配列添字ではなく一意のキーで要素を追跡し、`added` / `reused` は `new_keys` の順、`removed` は `old_keys` の順で返すことでコンポーネント状態を安全に再利用する。
- **リアクティブグラフとグリッチなし更新**：ひし形（diamond）依存を素朴なDFSで更新すると古い値と新しい値が混ざる不整合（グリッチ）や二重計算が起きる。
- **Kahnのアルゴリズム + `heapq`**：`changed` から到達可能な部分グラフだけを抽出し、重複辺を除いた上で入次数0のノードを辞書順に取り出すことで、決定的かつ循環検出（`ValueError`）付きの更新順序を得る。
