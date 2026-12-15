def dedupe_event(seen_ids, event_id):
    raise NotImplementedError


def backoff_delay(attempt, base_sec=1, cap_sec=60):
    raise NotImplementedError


def route_notification(event, prefs, seen_ids):
    raise NotImplementedError
