# Infrastructure as Code & GitOps: DAG Planning, Drift Detection, and Policy Guards

Declarative Infrastructure as Code (IaC) starts with a simple promise: write down the cloud infrastructure you want in version control, and let a tool reconcile reality to match it. In production, turning that promise into a *safe* workflow depends on three core engineering mechanisms: **DAG planning**, **three-way drift detection**, and **policy guards**.

```text
+-------------+       +-----------------+       +------------------+       +--------------+
| Git Desired | ----> | DAG Planner     | ----> | Policy Guards    | ----> | Cloud Apply  |
|   (code)    |       | (Kahn + heapq)  |       | (block delete /  |       | (reconcile   |
+-------------+       +-----------------+       |  replace)        |       |  live state) |
                             ^                  +------------------+       +--------------+
                             |
                   +--------------------+
                   | Three-Way Drift    |
                   | state / live / des |
                   +--------------------+
```

## 1. Dependency Graphs and Deterministic Planning

Resources rarely stand alone. A database needs a private subnet; a subnet needs a VPC; a DNS record needs a load balancer address. IaC tools model these dependencies as a **directed acyclic graph (DAG)**.

An edge `vpc -> subnet` means `vpc` must finish before `subnet` starts. The number of incoming edges a node has is its **in-degree**.

```text
  [vpc] ----+----> [subnet] ----+----> [app]
            |                   |
            +----> [sg] --------+
```

- `in_degree`: `vpc=0`, `subnet=1`, `sg=1`, `app=2`.

### Kahn's Algorithm with `heapq`

Using a plain queue produces *some* valid topological order, which can vary if dictionary order changes. Replacing the queue with a min-heap (`heapq`) produces a **deterministic lexicographical order**: whenever multiple resources have `in_degree == 0`, the alphabetically smallest resource ID is always emitted first.

In the diagram above:
1. Initial heap: `["vpc"]`.
2. Pop `"vpc"` -> decrement `"sg"` (now `0`) and `"subnet"` (now `0`). Heap: `["sg", "subnet"]`.
3. Pop `"sg"` (because `"sg" < "subnet"`) -> decrement `"app"` (now `1`). Heap: `["subnet"]`.
4. Pop `"subnet"` -> decrement `"app"` (now `0`). Heap: `["app"]`.
5. Pop `"app"`. Result: `["vpc", "sg", "subnet", "app"]`.

### Failure Modes That Must Raise `ValueError`

- **Missing dependency**: `"subnet": ["vpc"]` when `"vpc"` is not declared in `resources`.
- **Dependency cycle**: `"a": ["b"], "b": ["a"]` (or a self-loop `"a": ["a"]`). Nodes in a cycle never hit `in_degree == 0`, so `len(order) < len(resources)`.
- **Duplicate dependency entries**: If `"app": ["vpc", "vpc"]` is passed, deduplicating with `set(deps)` prevents double-counting `in_degree`, which would otherwise look like a phantom cycle.

## 2. Three-Way Drift Detection (`state`, `live`, `desired`)

As documented in [Terraform State](https://developer.hashicorp.com/terraform/cli/state), an IaC tool does not rely solely on live cloud APIs; it maintains a **state file** recording the last applied configuration. Comparing **three** dictionaries gives you clear operational attribution:

| Condition | Classification | Operational Meaning |
| --- | --- | --- |
| `live != state` | `external_drift` | Manual console edit, out-of-band delete, or unmanaged resource in `live`. |
| `live == state` and `desired != state` | `pending_apply` | Normal planned change committed in Git waiting to be applied. |
| `live == state` and `desired == state` | `in_sync` | Cloud reality, state record, and Git declaration all agree. |

### Why a Unique Sentinel Matters

A classic Python bug is writing `state.get(k) == live.get(k)`. If `state = {"opt": None}` and `live = {}`, both `.get("opt")` calls return `None`—falsely classifying a deleted key as `in_sync`!

Instead, create a unique sentinel **inside** the function:

```python
missing = object()
s = state.get(k, missing)
l = live.get(k, missing)
d = desired.get(k, missing)
```

Because `object()` only equals itself (`missing == missing` is `True`, `missing == None` is `False`), missing keys are never confused with explicit `None` values.

### Why `external_drift` Takes Priority

Suppose `state = {"sg.rule": "tcp/443"}`, `live = {"sg.rule": "tcp/22"}` (an emergency manual change), and `desired = {"sg.rule": "tcp/8443"}`. Checking `live != state` first reports `external_drift`, alerting the team to reconcile the out-of-band edit before applying a Git change on top of it.

## 3. GitOps Reconciliation and Policy Guards

According to the [OpenGitOps Principles](https://opengitops.dev/), a GitOps system is **declarative**, **versioned and immutable**, **pulled automatically**, and **continuously reconciled**. Continuous reconciliation creates a new risk: if a pull request accidentally renames a stateful resource ID, the planner turns that rename into a **destroy + create** (`replace`).

A **policy guard** acts as an automated gate between planning and applying:

```text
Action      Protected Type?   Result
----------  ---------------   -------
create      yes / no          allowed
update      yes / no          allowed
delete      no                allowed
replace     no                allowed
delete      yes               BLOCKED
replace     yes               BLOCKED
```

Because `replace` tears down the existing resource before creating a replacement, it carries the same outage and data-loss blast radius as `delete`. Returning `{"allowed": bool, "blocked": [...]}` in input order makes CI failure messages predictable and easy to audit.

## 4. Common Pitfalls

1. **Forgetting to check `len(order) != len(resources)`**: Kahn's algorithm silently returns a partial order on cyclic graphs if you omit the final length check.
2. **Counting raw dependency lists**: Duplicate entries like `["vpc", "vpc"]` inflate `in_degree` unless deduplicated via `set(deps)`.
3. **Comparing only `live` and `desired`**: Without `state`, you lose visibility into whether drift came from a human console edit or a pending Git commit.
4. **Treating `replace` as safe**: Renaming a Terraform resource or changing an immutable field triggers `replace`, which can wipe production databases or IP allocations.
5. **Reordering `blocked` addresses**: Preserving input order keeps policy violation logs aligned with the plan output operators review.

## ポイント要約（日本語）

- **DAGプランニング（Kahn法 + `heapq`）**：リソース間の依存関係を有向非巡回グラフ（DAG）として表現し、入次数（`in_degree`）が `0` になったノードから最小ヒープで辞書順に確定させる。存在しない依存先や循環依存（`len(order) != len(resources)`）は即座に `ValueError` で拒否する。
- **重複エッジの注意点**：`["vpc", "vpc"]` のような重複依存は `set(deps)` で除去しないと、入次数が過大にカウントされて誤ったサイクル検出の原因になる。
- **3方向ドリフト検出（`state` / `live` / `desired`）**：`live != state` を最優先で `external_drift`（管理外の手動変更・削除・未管理リソース）と判定し、`live == state` かつ `desired != state` を `pending_apply`（未適用のGit変更）、すべて一致を `in_sync` と分類する。
- **センチネル（`object()`）の活用**：`None` という有効な設定値と「キー自体が存在しない」状態を正確に区別するため、関数内で固有の `missing = object()` を生成して `.get(k, missing)` を使う。
- **GitOpsポリシーガード**：`protected_types` に対する `delete` と `replace`（破棄して再作成）を適用前に遮断する。`create` / `update` は許可し、`blocked` は入力順を保ったまま返す。
