# Solutions for Real-Time APIs: WebSockets, Server-Sent Events (SSE), and Backpressure

## `parse_sse_stream`

Normalize `\r\n` to `\n` and split the stream into blocks separated by `\n\n`. For each block, initialize `event = "message"`, `event_id = None`, and `data_lines = []`. Skip empty lines and comment lines starting with `:`. Split field lines on the first colon (`line.split(":", 1)`) and strip at most one leading space from `value` to match the SSE specification. Accumulate all `data:` lines and emit an event dictionary only when `data_lines` is non-empty, joining multi-line payloads with `\n`.

## `apply_backpressure`

Validate `max_size > 0` and verify `policy` is one of `("drop_newest", "drop_oldest", "reject")`, raising `ValueError` otherwise. Copy `queue` with `list(queue)` so caller-owned state is never mutated. For each incoming item, append directly when `len(q) < max_size` (incrementing `accepted`). When full, `drop_oldest` evicts index `0`, appends the new item, and increments both `accepted` and `dropped`; `drop_newest` and `reject` leave the queue untouched and increment `dropped`.

## `route_pubsub_messages`

Pre-convert each client's subscription list into a `set` for O(1) lookup and automatic deduplication, and initialize `routed` with an empty list for every client in `subscriptions`. Iterate over `events` in the outer loop so every client receives matching payloads in exact event order, appending each payload at most once per client.
