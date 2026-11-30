def check_host(known, host, offered):
    expected = known.get(host)
    if expected is None:
        return "unknown"
    if expected != offered:
        return "changed"
    return "known"


def allowed_key(accounts, user, offered):
    return offered in accounts.get(user, [])


def login_outcome(host_state, key_ok):
    if host_state == "unknown":
        return "verify first"
    if host_state == "changed":
        return "stop: changed key"
    if key_ok:
        return "session"
    return "access denied"
