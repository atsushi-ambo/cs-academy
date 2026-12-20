# Stacks and queues

A worker queue keeps jobs in arrival order while new jobs arrive.

## Mental model

A **stack** is LIFO (push/pop at one end). A **queue** is FIFO (enqueue at back, dequeue at front). You can build an amortized `O(1)` queue with two stacks (`incoming`, `outgoing`), or a fixed-capacity **circular buffer** wrapping with `(head + size) % capacity`.

```text
Two-stack queue:
  incoming [newer, newest] ──(move if outgoing empty)──> outgoing [older, oldest]
                       top                                                    top
```

| Structure | Order | Push / Enqueue | Pop / Dequeue | Typical use |
|---|---|---|---|---|
| Python `list` stack | LIFO | `O(1)` amortized | `O(1)` | Brackets, undo, DFS |
| Two-stack queue | FIFO | `O(1)` | `O(1)` amortized | FIFO from two stacks |
| Ring buffer | FIFO | `O(1)` (reject full) | `O(1)` | Bounded event/log buffers |

## Worked trace: Two-stack queue

1. `enqueue("scan")`, `enqueue("mail")` → `incoming = ["scan", "mail"]`, `outgoing = []`.
2. `dequeue()` → `outgoing` is empty; pop all from `incoming` onto `outgoing` (`["mail", "scan"]`), then pop `"scan"`.
3. `enqueue("auth")` → `incoming = ["auth"]`, `outgoing = ["mail"]`.
4. `dequeue()` → `outgoing` is non-empty; pop `"mail"` in `O(1)`.

## Common mistakes & edge cases

- **Cutting in line**: moving `incoming` onto a *non-empty* `outgoing` lets newer jobs jump ahead of older ones.
- **Empty or unclosed state**: guard `not stack` before `pop()`, and verify `stack` is empty after bracket matching (`"(()"`).
- **Full ring**: reject or overwrite when `size == capacity`.

## Interview pattern takeaway

Stacks pair nested symbols and defer work; two-stack queues and ring buffers test amortized analysis (each item moves at most once from `incoming` to `outgoing`).

## Model answer

New jobs go onto the input stack. When the output stack is empty, I move all input jobs to it. This puts the oldest job on top of the output stack.

## ポイント要約（日本語）

- **スタック（LIFO）**は末尾のみで出し入れし、括弧の対応判定やDFSに使います。
- **2スタックキュー（FIFO）**は `outgoing` が空のときだけ `incoming` を移すため、各要素の移動は最大1回で償却 `O(1)` になります。
- **リングバッファ**は `(head + size) % capacity` で折り返し、固定容量で `O(1)` 操作を実現します。
