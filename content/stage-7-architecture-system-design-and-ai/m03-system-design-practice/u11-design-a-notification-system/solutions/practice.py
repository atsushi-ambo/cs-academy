def dedupe_event(seen_ids, event_id):
    if not isinstance(event_id, str) or not event_id:
        raise ValueError("event_id must be a non-empty string")
    if event_id in seen_ids:
        return False
    seen_ids.add(event_id)
    return True


def backoff_delay(attempt, base_sec=1, cap_sec=60):
    if type(attempt) is not int or attempt < 0 or base_sec <= 0 or cap_sec < base_sec:
        raise ValueError("Invalid backoff parameters")
    return min(cap_sec, base_sec * (2 ** attempt))


def route_notification(event, prefs, seen_ids):
    event_id = event["id"]
    if event_id in seen_ids:
        return []
    seen_ids.add(event_id)
    enabled = set(prefs.get(event["user_id"], ()))
    return [
        (channel, event["user_id"], event_id)
        for channel in event["channels"]
        if channel in enabled
    ]
