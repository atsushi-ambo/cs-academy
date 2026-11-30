def lookup_addresses(records, name, kind):
    return records.get((name, kind), [])[:]


def certificate_status(host, names, now, expires_at):
    if host not in names:
        return "name mismatch"
    if now >= expires_at:
        return "expired"
    return "valid"


def release_status(answers, expected, tls_ok, health):
    if not answers or set(answers) != set(expected):
        return "dns"
    if not tls_ok:
        return "tls"
    if health != 200:
        return "app"
    return "ready"
