def publish_event(subscriptions, topic, event):
    return [(subscriber, event) for subscriber in subscriptions.get(topic, ())]


def apply_idempotent_charges(events, seen_keys):
    updated_seen = set(seen_keys)
    total = 0
    for event in events:
        key = event["key"]
        if key not in updated_seen:
            updated_seen.add(key)
            total += event["amount"]
    return total, updated_seen


def bounded_queue_sim(events, capacity):
    from collections import deque

    queue = deque()
    results = []
    for event in events:
        action = event[0]
        if action == "enqueue":
            if len(queue) < capacity:
                queue.append(event[1])
                results.append("accepted")
            else:
                results.append("rejected")
        elif action == "dequeue":
            if queue:
                results.append(queue.popleft())
            else:
                results.append("empty")
    return results, list(queue)


def process_with_dlq(messages, handler, max_attempts):
    if max_attempts < 1:
        raise ValueError("invalid max_attempts")
    processed = []
    dlq = []
    for msg in messages:
        succeeded = False
        for _ in range(max_attempts):
            try:
                if handler(msg):
                    succeeded = True
                    break
            except Exception:
                pass
        if succeeded:
            processed.append(msg["id"])
        else:
            dlq.append({"id": msg["id"], "payload": msg["payload"], "attempts": max_attempts})
    return {"processed": processed, "dlq": dlq}
