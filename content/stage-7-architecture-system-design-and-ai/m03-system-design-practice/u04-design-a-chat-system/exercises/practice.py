def send_group_message(channel_id, sender, text, members, inboxes, counters):
    raise NotImplementedError


def sync_inbox(messages, last_seen_seq):
    raise NotImplementedError


def online_users(heartbeats, now, timeout=30):
    raise NotImplementedError
