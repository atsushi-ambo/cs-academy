# Real-Time APIs: WebSockets, Server-Sent Events (SSE), and Backpressure

Conventional REST APIs follow a request/response rhythm: the client sends a request, the server sends a response, and the transaction ends. That model fits CRUD operations well, yet falls short when the server needs to push live updates the instant something happens—build logs, deployment progress, live telemetry, or collaborative edits. This unit compares the main real-time delivery patterns and walks through three core building blocks every streaming backend needs: **SSE wire parsing**, **bounded-queue backpressure**, and **publish-subscribe (Pub/Sub) fan-out routing**.

## Comparing Real-Time Transport Options

Before adding a streaming endpoint, match the transport to the traffic shape:

```text
Short Polling:   Client --GET--> Server --200--> Client   (repeat every N seconds)
Long Polling:    Client --GET--> Server [waits...] --200--> Client (reconnect loop)
SSE (HTTP):      Client --GET--> Server ===data: ...===> Client   (one-way stream)
WebSocket:       Client <=upgrade=> Server <===frames===> Client  (full-duplex)
```

| Pattern | Direction | Wire Protocol | Auto-Reconnect | Best Fit |
| --- | --- | --- | --- | --- |
| Short Polling | Client asks | HTTP | N/A | Low-frequency checks (every 30–60 s) |
| Long Polling | Client asks | HTTP | Manual loop | Legacy proxy environments |
| **SSE** | Server -> Client | HTTP (`text/event-stream`) | Built in (`Last-Event-ID`) | Dashboards, log tails, notifications |
| **WebSocket** | Bidirectional (**full-duplex**) | `ws://` / `wss://` upgrade | Manual with backoff | Chat, multiplayer games, whiteboards |

Reach for **Server-Sent Events (SSE)** whenever updates flow only from server to client. Because SSE is ordinary HTTP, it passes through standard load balancers, supports standard headers, and automatically reconnects in browsers via the `EventSource` API—sending `Last-Event-ID` so the server can replay missed events. Choose **WebSockets** when the client also streams frequent messages (keystrokes, cursor moves, audio frames) and needs true **full-duplex** communication without HTTP overhead per frame.

## Server-Sent Events (SSE) Wire Format

The official SSE specification defines a minimal UTF-8 **event stream** format. Messages are blocks separated by a blank line (`\n\n` after normalizing `\r\n` to `\n`). Inside each block, lines follow `field: value`:

```text
: heartbeat comment          <-- ignored (starts with ':')

event: deploy                <-- overrides default event="message"
id: 42                       <-- sets id="42" (used by Last-Event-ID)
data: service started        <-- line 1 of data
data: port=8080              <-- line 2 of data (joined with '\n')
                             <-- blank line dispatches the event!
```

Important parsing rules from the MDN and HTML Living Standard specifications:
1. **Normalize line endings**: Replace `\r\n` with `\n` before splitting blocks on `\n\n`.
2. **Ignore comments**: Any line starting with `:` is a comment. Servers commonly send `: keep-alive\n\n` as a **heartbeat** to prevent idle proxies from closing the socket.
3. **Strip one optional leading space**: After splitting on the *first* colon (`line.split(":", 1)`), remove at most **one** leading space (`" "`). If the wire sends `data:  indented`, the parsed payload keeps one space: `" indented"`.
4. **Join multiple `data:` lines**: Concatenate all `data:` lines in a block with `"\n"`.
5. **Defaults and empty blocks**: Default `event` is `"message"`, default `id` is `None`. If a block has **no** `data:` lines (for example, a comment-only heartbeat or a trailing empty string after `\n\n`), skip it completely.

### Worked Trace: `parse_sse_stream`

Suppose `raw_text` is:

```text
: ping\r\n\r\nevent: warn\r\nid: 9\r\ndata: disk 90%\r\ndata: node-1\r\n\r\n
```

| Block | Non-comment lines | `event` | `id` | `data_lines` | Emitted? |
| --- | --- | --- | --- | --- | --- |
| 1 | `[]` | `"message"` | `None` | `[]` | No (no `data:`) |
| 2 | `["event: warn", "id: 9", "data: disk 90%", "data: node-1"]` | `"warn"` | `"9"` | `["disk 90%", "node-1"]` | Yes (`"disk 90%\nnode-1"`) |
| 3 | `[]` | `"message"` | `None` | `[]` | No (trailing blank) |

## Bounded Queues and Backpressure

Streaming systems fail abruptly when a fast producer meets a slow consumer (a client on a flaky mobile link, or a tab paused in the background). Without a limit, pending messages pile up in RAM until the server hits an OOM kill.

**Backpressure** enforces a contract using a **bounded queue** of capacity `max_size`. When the queue is full (`len(q) == max_size`), one of three explicit policies decides what happens to the next incoming item:

```text
Queue (max_size = 2):  [ old_1 | old_2 ]   <-- incoming: new_3

  drop_newest : [ old_1 | old_2 ]          (new_3 discarded; dropped += 1)
  drop_oldest : [ old_2 | new_3 ]          (old_1 evicted; accepted += 1, dropped += 1)
  reject      : [ old_1 | old_2 ]          (new_3 refused; dropped += 1)
```

- **`drop_newest`**: Preserves earlier ordered events and drops new arrivals. Useful for append-only audit logs where you must not leave gaps in history already accepted.
- **`drop_oldest`**: Evicts the oldest queued item (index `0`) to make room for the newest. Best for live metrics, stock tickers, or location pins where fresh state matters more than stale history.
- **`reject`**: Refuses the incoming item immediately so upstream callers receive a clear signal to retry with backoff or shed load.

Always **copy** the input queue (`q = list(queue)`) before mutating it inside a pure helper function. Mutating caller-owned lists causes subtle state bugs when callers compare before/after snapshots.

### Worked Trace: `apply_backpressure(["a", "b"], ["c", "d"], 2, "drop_oldest")`

| Incoming item | `q` before | `len(q) < max_size`? | Action | `q` after | `accepted` | `dropped` |
| --- | --- | --- | --- | --- | ---: | ---: |
| `"c"` | `["a", "b"]` | False | Pop `"a"`, append `"c"` | `["b", "c"]` | 1 | 1 |
| `"d"` | `["b", "c"]` | False | Pop `"b"`, append `"d"` | `["c", "d"]` | 2 | 2 |

Notice why `accepted` and `dropped` are *both* `2`: two new items entered the queue, and two old items were evicted to keep the queue within `max_size = 2`.

## Publish-Subscribe (Pub/Sub) Fan-Out Routing

In a **publish-subscribe** architecture, producers emit events tagged with a `topic` without tracking individual connections. A router fans each event out (**fan-out**) to every client subscribed to that topic:

```text
                       +--> client_a (["alerts", "metrics"]) -> gets event
Event(topic="alerts") -+--> client_b (["metrics"])           -> skipped
                       +--> client_c (["alerts", "alerts"])  -> gets event ONCE
```

Two correctness invariants matter when implementing `route_pubsub_messages`:
1. **Preserve event order**: Loop over `events` in the outer loop so each client sees matching payloads in exact arrival order.
2. **Deduplicate subscriptions**: Convert each client's topic list into a `set` so listing `"alerts"` twice never delivers duplicate messages.
3. **Include idle clients**: Initialize `{cid: [] for cid in subscriptions}` so clients with zero matching events still appear with an empty list `[]`.

## Common Mistakes to Watch Out For

1. **Using `.strip()` instead of removing one leading space**: `line.split(":", 1)[1].strip()` silently deletes intentional indentation and trailing whitespace inside SSE payloads.
2. **Emitting events without `data:`**: Heartbeat comments (`: ping`) and trailing blank blocks produce empty `data_lines`; always guard with `if data_lines:`.
3. **Mutating the input queue**: Writing `q = queue` aliases the caller's list. Use `q = list(queue)`.
4. **Under-counting evictions in `drop_oldest`**: Evicting an older item still drops an item—both `accepted` and `dropped` increment by `1`.
5. **Duplicate Pub/Sub delivery**: Checking `topic in list_of_topics` works only if you iterate clients once; iterating over each subscribed topic sends duplicates whenever a client subscribes to the same topic twice.

## ポイント要約（日本語）

- **プロトコル選択**：サーバーからの片方向配信なら HTTP 上で動き自動再接続（`Last-Event-ID`）を備えた **SSE** がシンプル。チャットやゲームなど双方向の **全二重（full-duplex）** 通信が必要な場面で **WebSocket** を選ぶ。
- **SSE のワイヤー形式**：`\r\n` を `\n` に正規化し、`\n\n` 区切りのブロックごとに解析する。`:` 始まりのコメント行（ハートビート）は無視し、`data:` 行は複数あれば `\n` で結合する。コロンの直後の半角スペースは**最大1文字だけ**取り除き、`data:` が無いブロックはスキップする。
- **有界キューとバックプレッシャー**：遅い消費者が接続したままになるとメモリが枯渇するため、`max_size` を持つ有界キューで `drop_newest`（新着破棄）・`drop_oldest`（最古破棄）・`reject`（拒否）のいずれかを明示する。入力キューは必ずコピーしてから操作する。
- **Pub/Sub ファンアウト**：購読者リストを `set` で重複排除し、全クライアントキーを空リストで初期化して、到着順（イベント外ループ）で配信する。
