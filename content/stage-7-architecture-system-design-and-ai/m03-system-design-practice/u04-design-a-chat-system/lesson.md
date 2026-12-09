# Design a chat system

## Why this matters

Real-time chat apps (WhatsApp, Slack, Discord) combine persistent bidirectional connections, strict per-channel ordering, offline message sync, and lightweight presence tracking.

## Core message flow

```text
Sender --WebSocket--> Chat Server --assign seq--> Message Store / Offline Inbox
                                       |
                                       +--> Push to online recipients (WebSocket)
                                       +--> Push notification if offline
```

## Key design decisions

- **Per-conversation sequence IDs**: Never trust client timestamps for ordering; assign a monotonic `seq` per channel on the server.
- **Monotonic delivery receipts**: Enforce `sent -> delivered -> read` so out-of-order network packets cannot regress a receipt from `read` back to `delivered`.
- **Offline inbox sync**: Each client stores `last_seen_seq` and requests `seq > last_seen_seq` sorted ascending when reconnecting.
- **Heartbeat presence**: Mark a user online when `0 <= now - last_heartbeat <= timeout` so brief network hiccups do not cause status flapping.

## Common mistakes

- Relying on client device clocks to sort chat messages.
- Overwriting receipt status blindly with the latest arriving packet instead of enforcing monotonic transitions.
- Marking users offline immediately on a single dropped packet without a heartbeat grace period.

## Summary

Use server-assigned sequence IDs for order, monotonic state checks for receipts, cursor sync for offline devices, and heartbeat timeouts for stable presence.

### Model answer

A chat server assigns a per-conversation sequence ID to every message so all clients see the exact same order regardless of device clock skew. When a user is offline, messages are stored in their inbox and fetched on reconnect using their last seen sequence cursor (seq > last_seen_seq). Delivery receipts advance monotonically from sent to delivered to read so delayed network packets never downgrade state. Presence relies on periodic heartbeats with a grace period timeout so brief mobile drops do not flicker the user offline.
