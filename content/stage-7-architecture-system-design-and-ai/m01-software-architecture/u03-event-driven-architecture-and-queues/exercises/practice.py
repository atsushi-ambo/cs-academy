def publish_event(subscriptions, topic, event):
    raise NotImplementedError


def apply_idempotent_charges(events, seen_keys):
    raise NotImplementedError


def bounded_queue_sim(events, capacity):
    raise NotImplementedError


def process_with_dlq(messages, handler, max_attempts):
    raise NotImplementedError
