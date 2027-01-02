def parse_sse_stream(raw_text):
    """Parse a Server-Sent Events (SSE) wire stream into event dictionaries.

    Rules:
        - Normalize CRLF ('\\r\\n') line endings to LF ('\\n').
        - Split event blocks on blank lines ('\\n\\n').
        - Ignore empty lines and comment lines starting with ':'.
        - Split field lines on the first ':'; strip at most one leading space
          from the value. A line without ':' has an empty value.
        - Default event name is 'message' and default id is None.
        - Join multiple 'data:' lines in a block with '\\n'.
        - Skip blocks that contain no 'data:' lines.

    Returns:
        list[dict]: Each dict has keys 'event' (str), 'data' (str), 'id' (str | None).
    """
    raise NotImplementedError("Implement parse_sse_stream")


def apply_backpressure(queue, incoming, max_size, policy):
    """Apply a bounded-queue backpressure policy to incoming items.

    Validate that max_size > 0 and policy is one of
    ('drop_newest', 'drop_oldest', 'reject'); otherwise raise ValueError.

    Work on a copy of queue (do not mutate the caller's list). Process each
    item in incoming:
        - If len(q) < max_size: append item and increment accepted.
        - Otherwise:
            - 'drop_oldest': pop index 0, append item, increment accepted and dropped.
            - 'drop_newest' or 'reject': increment dropped.

    Returns:
        dict: {'queue': list, 'accepted': int, 'dropped': int}
    """
    raise NotImplementedError("Implement apply_backpressure")


def route_pubsub_messages(subscriptions, events):
    """Route publish/subscribe events to subscribed clients in event order.

    subscriptions maps client_id -> list of subscribed topic names.
    events is a list of {'topic': str, 'payload': str}.

    Return a dict mapping every client_id in subscriptions to its list of
    received payloads in event order. Each client receives an event at most
    once even if a topic appears multiple times in its subscription list.
    """
    raise NotImplementedError("Implement route_pubsub_messages")
