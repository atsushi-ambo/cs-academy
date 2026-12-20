# Doubly linked lists: insert, delete, and the prev/next invariant

A maintenance tool can walk a job list in either direction and splice or remove a known node in `O(1)` time.

## Mental model

Each node stores `prev` and `next`. Adjacent nodes `(A, B)` must satisfy the **prev/next invariant**: `A.next is B` and `B.prev is A`. Knowing a node `X` gives both `X.prev` and `X.next`, so unlinking or inserting around `X` updates at most four links in `O(1)`.

```text
None <- [scan] <-> [mail] -> None

Insert [sync] between [scan] and [mail]:
  sync.prev = scan;  sync.next = mail
  scan.next = sync;  mail.prev = sync
```

| Operation | Singly linked list | Doubly linked list |
|---|---|---|
| Remove `tail` | `O(n)` | `O(1)` |
| Detach known `node` | `O(n)` (must find `prev`) | `O(1)` |
| Full link check | `O(n)` | `O(n)` |
| Links per node | 1 (`next`) | 2 (`prev`, `next`) |

## Worked trace: Detaching a middle node

Given `head -> [scan] <-> [sync] <-> [mail] <- tail`, detach `node = sync`:
1. Save `left = node.prev` (`scan`) and `right = node.next` (`mail`).
2. If `left` exists, `left.next = right`; else `head = right`.
3. If `right` exists, `right.prev = left`; else `tail = left`.
4. Clear `node.prev = node.next = None` and decrement `size`.

## Common mistakes & edge cases

- **Fixing only one direction**: updating `scan.next` without `mail.prev` breaks reverse walks and later deletions.
- **Single-node / endpoint edits**: removing the only node must set both `head = None` and `tail = None` (sentinel `dummy_head`/`dummy_tail` nodes avoid these branches).
- **Cycle checks**: verify `head.prev is None`, `tail.next is None`, `curr.next.prev is curr`, and visited count equals `size`.

## Interview pattern takeaway

Doubly linked lists power **LRU Cache**, **LFU Cache**, and **Browser History** whenever a hash map jumps to a node that must be deleted or moved in `O(1)`.

## Model answer

A known node gives me both neighbors. I can join them in constant time. To check the whole chain, I walk from the head and compare each prev link with the node I just left.

## ポイント要約（日本語）

- **双方向連結リスト**は `prev` と `next` を持つため、参照が分かっているノードの挿入・切り離しを `O(1)` で行えます。
- 常に `A.next is B` かつ `B.prev is A` の**不変条件**を保つため、挿入・削除時は必ず双方向のリンクを更新します。
- 先頭・末尾・要素1個の境界では `head` と `tail` の更新漏れ（や番兵ノードの活用）に注意してください。
