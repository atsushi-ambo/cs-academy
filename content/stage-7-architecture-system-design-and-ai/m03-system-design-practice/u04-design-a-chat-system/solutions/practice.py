def send_group_message(channel_id, sender, text, members, inboxes, counters):
    seq = counters.get(channel_id, 0) + 1
    counters[channel_id] = seq
    message = {
        "channel": channel_id,
        "seq": seq,
        "sender": sender,
        "text": text,
    }
    for member in members:
        if member != sender:
            inboxes.setdefault(member, []).append(message)
    return message


def sync_inbox(messages, last_seen_seq):
    missing = sorted(
        (msg for msg in messages if msg["seq"] > last_seen_seq),
        key=lambda msg: msg["seq"],
    )
    return {
        "messages": missing,
        "new_cursor": missing[-1]["seq"] if missing else last_seen_seq,
    }


def online_users(heartbeats, now, timeout=30):
    if timeout < 0:
        raise ValueError("timeout must be non-negative")
    return sorted(
        user_id
        for user_id, ts in heartbeats.items()
        if ts is not None and 0 <= now - ts <= timeout
    )
