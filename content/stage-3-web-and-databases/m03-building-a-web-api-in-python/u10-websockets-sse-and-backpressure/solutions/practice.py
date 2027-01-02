def parse_sse_stream(raw_text):
    """Parse a Server-Sent Events (SSE) wire stream into event dictionaries."""
    events = []
    normalized = raw_text.replace("\r\n", "\n")
    for block in normalized.split("\n\n"):
        event = "message"
        event_id = None
        data_lines = []
        for line in block.split("\n"):
            if not line or line.startswith(":"):
                continue
            if ":" in line:
                field, value = line.split(":", 1)
                if value.startswith(" "):
                    value = value[1:]
            else:
                field, value = line, ""
            if field == "data":
                data_lines.append(value)
            elif field == "event":
                event = value
            elif field == "id":
                event_id = value
        if data_lines:
            events.append({"event": event, "data": "\n".join(data_lines), "id": event_id})
    return events


def apply_backpressure(queue, incoming, max_size, policy):
    """Apply a bounded-queue backpressure policy to incoming items."""
    if max_size <= 0:
        raise ValueError("max_size must be positive")
    if policy not in ("drop_newest", "drop_oldest", "reject"):
        raise ValueError(f"Unknown backpressure policy: {policy}")
    q = list(queue)
    accepted = 0
    dropped = 0
    for item in incoming:
        if len(q) < max_size:
            q.append(item)
            accepted += 1
        elif policy == "drop_oldest":
            q.pop(0)
            q.append(item)
            accepted += 1
            dropped += 1
        else:
            dropped += 1
    return {"queue": q, "accepted": accepted, "dropped": dropped}


def route_pubsub_messages(subscriptions, events):
    """Route publish/subscribe events to subscribed clients in event order."""
    topic_sets = {client_id: set(topics) for client_id, topics in subscriptions.items()}
    routed = {client_id: [] for client_id in subscriptions}
    for event in events:
        topic = event["topic"]
        payload = event["payload"]
        for client_id, topics in topic_sets.items():
            if topic in topics:
                routed[client_id].append(payload)
    return routed
